/* Host tests only. All thresholds and timings here are arbitrary test fixtures. */
#include "journal.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
static uint64_t mem[8];
static bool bad_read, bad_write;
static bool get(uint16_t i, uint64_t *x) { *x = mem[i]; return !bad_read; }
static bool put(uint16_t i, uint64_t x)
{
    assert(mem[i] == UINT64_MAX);
    if (bad_write) return false;
    mem[i] = x;
    return true;
}
static const struct flash page = {8,get,put};
static enum record readback(void) { return journal_read(&page); }
static bool append(enum record r) { return journal_append(&page,r); }
static struct output out;
static struct input in;
static struct hv h;
static void drive(struct output x)
{
    if (x.arm && x.cell_auth) assert(readback() == PENDING);
    assert(!x.charge || (x.boost && x.arm && x.hold));
    assert(!x.ready || x.charge);
    out = x;
}
static void boot(void)
{
    hv_init(&h,(struct io){readback,append,drive},
            (struct config){500,17000,23000,26000,2,4,10,1000});
    in = (struct input){.src=CELL,.uv_ok=true,.interlocks_ok=true,
                          .writable=true,.adc_ok=true};
}
static void fresh(void)
{
    bad_read = bad_write = false;
    memset(mem,0xff,sizeof mem);
    mem[0] = journal_word(0,CLEAN);
    boot();
}
static void tick(uint32_t dt, uint16_t mv)
{
    in.sample_ms = in.now_ms += dt;
    in.tp3_mv = mv;
    hv_step(&h,in);
}
static void begin(void)
{
    assert(hv_start(&h,in));
    assert(!out.arm);
    tick(2,0);
    assert(out.arm && !out.hold);
    in.latched = true;
    tick(2,0);
    assert(out.hold && !out.boost);
    tick(2,0);
    assert(out.boost && !out.charge);
    tick(4,0);
    assert(out.charge && !out.ready);
}
static void almost(void)
{
    begin();
    for (int n=0;n<999;n++) tick(10,18000);
    tick(9,18000);
    assert(!out.ready && !h.at10_mv);
}
static void off(void)
{
    assert(!out.arm && !out.hold && !out.boost && !out.charge && !out.ready);
}
int main(void)
{
    fresh(); in.sample_ms = in.now_ms = UINT32_MAX-400;
    almost(); tick(1,17000);
    assert(out.ready && !out.full && h.at10_mv == 17000);
    tick(10,23000); assert(out.ready && out.full);
    in.stop = true; tick(1,23000); off();
    assert(readback() == CLEAN);
    tick(500,400); assert(h.stage == DONE && h.dump_verified);
    fresh(); almost(); tick(1,16999); off();
    assert(h.reason == LOW_10S && readback() == CHARGE_LOCK);
    tick(1000,13000); assert(!h.dump_verified && h.stage == FAULT);
    boot(); assert(!hv_start(&h,in));
    in.src = EXTERNAL; almost(); tick(1,20000); assert(out.ready);
    in.src = CELL; tick(1,20000); off();
    assert(h.reason == TRANSFER && readback() == CHARGE_LOCK);
    fresh(); begin(); boot(); assert(!hv_start(&h,in) && readback() == PENDING);
    fresh(); almost(); tick(1,18000); in.uv_ok = false; tick(1,17500); off();
    assert(readback() == UV_LOCK);
    boot(); assert(!hv_start(&h,in)); in.src = EXTERNAL; almost();
    tick(1,5000); off(); assert(readback() == UV_LOCK);
    fresh(); begin(); in.writable = in.uv_ok = false; tick(1,3000); off();
    assert(readback() == PENDING && h.storage_error);
    fresh(); almost(); in.now_ms++; hv_step(&h,in);
    assert(!out.ready); tick(1,17500); assert(out.ready);
    tick(1,15000); off(); assert(h.reason == LOST_CHARGE);
    fresh(); begin(); in.latched = false; tick(1,0); off(); assert(h.reason == FEEDBACK);
    fresh(); begin(); tick(11,10); off(); assert(h.reason == TIMEOUT);
    fresh(); begin(); in.adc_ok = false; tick(1,0); off(); assert(h.reason == ADC);
    fresh(); begin(); tick(1,26000); off(); assert(h.reason == OVERVOLTAGE);
    fresh(); h.cfg.min10_mv=0; assert(!hv_start(&h,in));
    fresh(); bad_write=true; assert(!hv_start(&h,in)); off();
    fresh(); bad_read=true; assert(!hv_start(&h,in)); off();
    fresh(); mem[0] ^= 32; assert(!hv_start(&h,in));
    fresh(); mem[2]=journal_word(2,PENDING); assert(!hv_start(&h,in));
    fresh(); mem[0]=UINT64_MAX; assert(!hv_start(&h,in));
    fresh(); for(int i=0;i<3;i++){assert(append(PENDING));assert(append(CLEAN));}
    assert(!hv_start(&h,in)); off();
    fresh(); begin(); in.interlocks_ok=false; tick(1,0); off();
    assert(h.reason==INHIBIT && readback()==CLEAN);
    fresh(); begin(); in.src=EXTERNAL; tick(1,3000); off();
    assert(readback()==FAULT_LOCK);
    fresh(); almost(); in.src=CELL; in.uv_ok=false; in.stop=true;
    tick(1,21000); off(); assert(readback()==UV_LOCK);
    fresh(); in.uv_ok=false; assert(!hv_start(&h,in)); assert(readback()==CLEAN);
    in.startup_uv_timeout=true; assert(!hv_start(&h,in)); off();
    assert(readback()==UV_LOCK);
    fresh(); almost(); in.now_ms+=9; hv_step(&h,in);
    in.now_ms+=10; in.sample_ms=in.now_ms; hv_step(&h,in);
    off(); assert(h.reason==LATE);
    puts("PASS: sequencing, 10 s, discharge, interlocks, source, UV, reset and Flash");
}
