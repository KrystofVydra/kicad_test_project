#include "hv_control.h"

#define CHECK_MS 10000u

static void enter(struct hv *h, enum stage s, uint32_t now)
{
    h->stage = s;
    h->since = now;
    struct output out = {0};
    if (s >= SELECT && s <= READY) {
        out.cell_auth = h->src == CELL;
        out.arm = s >= ARM;
        out.hold = s >= HOLD;
        out.boost = s >= BOOST;
        out.charge = s >= CHARGING;
        out.ready = s == READY;
    }
    h->io.drive(out);
}

void hv_init(struct hv *h, struct io io, struct config cfg)
{
    *h = (struct hv){ .io = io, .cfg = cfg };
    enter(h, IDLE, 0);
}

static bool store(struct hv *h, enum record rec)
{
    if (h->io.append(rec) && h->io.read() == rec) return true;
    h->storage_error = true;
    return false;
}

static void stop(struct hv *h, struct input in, enum reason why)
{
    enter(h, DUMP, in.now_ms); /* always remove permits before any Flash access */
    h->reason = why;
    if (h->src != CELL) return;
    if (!in.writable) {
        h->storage_error = true; /* PENDING is already a persistent inhibit */
        if (why == NONE) h->reason = NVM;
        return;
    }
    enum record rec = (why == NONE || why == INHIBIT) ? CLEAN : why == UNDERVOLTAGE ? UV_LOCK :
                      why == LOW_10S ? CHARGE_LOCK : FAULT_LOCK;
    if (!store(h, rec) && why == NONE) h->reason = NVM;
}

static bool fresh(struct hv *h, struct input in)
{
    return in.adc_ok && in.now_ms - in.sample_ms <= h->cfg.max_step_ms;
}

bool hv_start(struct hv *h, struct input in)
{
    if (h->stage != IDLE && h->stage != DONE && h->stage != FAULT) return false;
    struct config c = h->cfg;
    if (!(c.empty_mv && c.empty_mv < c.min10_mv && c.min10_mv < c.full_mv &&
          c.full_mv < c.ceiling_mv && c.settle_ms && c.boost_ms &&
          c.max_step_ms && c.max_step_ms < CHECK_MS && c.dump_timeout_ms)) {
        h->reason = CONFIG;
        return false;
    }
    /* Never treat U4's ordinary power-up reset interval as a cell fault.
       The board layer qualifies the startup timeout on a stable J1. */
    if (in.src == CELL && !in.uv_ok && in.startup_uv_timeout && !in.stop) {
        h->src = CELL;
        h->dump_verified = false;
        if (h->io.read() == CLEAN && in.writable && store(h,PENDING)) {
            stop(h,in,UNDERVOLTAGE);
        } else {
            enter(h,DUMP,in.now_ms);
            h->reason = UNDERVOLTAGE;
            if (!in.writable) h->storage_error = true;
        }
        return false;
    }
    if ((in.src != CELL && in.src != EXTERNAL) || !in.uv_ok || !in.interlocks_ok ||
        in.stop || !fresh(h,in) || in.tp3_mv > c.empty_mv) return false;
    /* A fault never retries on the same supply during this boot. */
    if (h->stage == FAULT && h->src == in.src && h->reason != INHIBIT) return false;
    if (in.src == CELL) {
        if (h->io.read() != CLEAN || h->storage_error) {
            h->reason = LOCKED;
            return false;
        }
        if (!in.writable || !store(h,PENDING)) {
            h->reason = NVM;
            return false;
        }
    }
    h->src = in.src;
    h->reason = NONE;
    h->at10_mv = 0;
    h->dump_verified = false;
    h->last = in.now_ms;
    enter(h,SELECT,in.now_ms);
    return true;
}

void hv_step(struct hv *h, struct input in)
{
    uint32_t now = in.now_ms, elapsed = now - h->since;
    struct config c = h->cfg;
    if (h->stage == DUMP) {
        if (fresh(h,in) && now - in.sample_ms <= elapsed && in.tp3_mv <= c.empty_mv) {
            h->dump_verified = true;
            enter(h,h->reason == NONE ? DONE : FAULT,now);
        } else if (elapsed >= c.dump_timeout_ms) {
            if (h->reason == NONE) h->reason = RESIDUAL;
            enter(h,FAULT,now);
        }
        return;
    }
    if (h->stage < SELECT || h->stage > READY) return;
    enum reason why = NONE;
    if (!in.uv_ok) why = UNDERVOLTAGE;
    else if (h->src != in.src) why = TRANSFER;
    else if (now - h->last > c.max_step_ms) why = TIMEOUT;
    else if (h->stage >= HOLD && !in.latched) why = FEEDBACK;
    else if (!fresh(h,in)) why = ADC;
    else if (in.tp3_mv >= c.ceiling_mv) why = OVERVOLTAGE;
    else if (h->stage == CHARGING && elapsed >= CHECK_MS) {
        /* Use only a sample taken on or after the decision boundary. */
        if (elapsed > CHECK_MS + c.max_step_ms) why = LATE;
        else if (now - in.sample_ms <= elapsed - CHECK_MS) {
            h->at10_mv = in.tp3_mv;
            if (in.tp3_mv < c.min10_mv) why = LOW_10S;
            else if (!in.stop && in.interlocks_ok) h->stage = READY;
        }
    } else if (h->stage == READY && in.tp3_mv < c.min10_mv) why = LOST_CHARGE;
    if (why == NONE && !in.interlocks_ok) why = INHIBIT;
    if (why != NONE || in.stop) {
        stop(h,in,why);
        return;
    }
    h->last = now;
    switch (h->stage) {
    case SELECT:
        if (elapsed >= c.settle_ms) enter(h,ARM,now);
        break;
    case ARM:
        if (elapsed >= c.settle_ms) {
            if (!in.latched) stop(h,in,FEEDBACK);
            else enter(h,HOLD,now);
        }
        break;
    case HOLD:
        if (elapsed >= c.settle_ms) enter(h,BOOST,now);
        break;
    case BOOST:
        if (elapsed >= c.boost_ms) enter(h,CHARGING,now);
        break;
    case CHARGING:
    case READY:
        /* Keep Q5 connected for analogue regulation at the U13 setpoint.
           full_mv is a status threshold. Do not cycle the precharge circuit. */
        h->io.drive((struct output){ .cell_auth = h->src == CELL, .arm = true,
            .hold = true, .boost = true, .charge = true, .ready = h->stage == READY,
            .full = in.tp3_mv >= c.full_mv });
        break;
    default: break;
    }
}
