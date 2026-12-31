#ifndef HV_CONTROL_H
#define HV_CONTROL_H
#include <stdbool.h>
#include <stdint.h>

enum source { INVALID, CELL, EXTERNAL };
enum record { UNKNOWN, CLEAN, PENDING, UV_LOCK, CHARGE_LOCK, FAULT_LOCK };
enum stage { IDLE, SELECT, ARM, HOLD, BOOST, CHARGING, READY, DUMP, DONE, FAULT };
enum reason { NONE, LOCKED, CONFIG, NVM, UNDERVOLTAGE, TRANSFER, INHIBIT,
              FEEDBACK, ADC, LATE, LOW_10S, LOST_CHARGE, TIMEOUT, OVERVOLTAGE, RESIDUAL };
struct config {
    uint16_t empty_mv, min10_mv, full_mv, ceiling_mv;
    uint32_t settle_ms, boost_ms, max_step_ms, dump_timeout_ms;
};
struct input {
    uint32_t now_ms, sample_ms;  /* monotonic, same clock, wraps modulo 2^32 */
    uint16_t tp3_mv;             /* calibrated, after divider correction */
    enum source src;             /* stable, qualified source */
    bool uv_ok, startup_uv_timeout, interlocks_ok, latched, adc_ok, writable, stop;
};
struct output {
    bool cell_auth, arm, hold, boost, charge, ready, full;
};
struct io {
    enum record (*read)(void);  /* UNKNOWN on any error or unprovisioned page */
    bool (*append)(enum record); /* synchronous durable append, never erase here */
    void (*drive)(struct output); /* no solenoid commands, see integration notes */
};
struct hv {
    struct config cfg;
    struct io io;
    enum source src;
    enum stage stage;
    enum reason reason;
    uint32_t since, last;
    uint16_t at10_mv;
    bool dump_verified, storage_error;
};
/* Call at boot with all GPIO safe, then start only on a fresh request. */
void hv_init(struct hv *, struct io, struct config);
bool hv_start(struct hv *, struct input);
void hv_step(struct hv *, struct input);
#endif
