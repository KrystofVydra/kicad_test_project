#include "journal.h"

uint64_t journal_word(uint16_t index, enum record rec)
{
    uint32_t x = 0xB6000000u | ((uint32_t)index << 8) | (uint8_t)rec;
    return ((uint64_t)~x << 32) | x;
}

static enum record scan(const struct flash *f, uint16_t *next)
{
    *next = 0;
    enum record prev = UNKNOWN;
    for (uint16_t i = 0; i < f->count; i++) {
        uint64_t word;
        if (!f->get(i,&word)) return UNKNOWN;
        if (word == UINT64_MAX) continue;
        enum record rec = (enum record)(word & 255);
        if (i != *next || rec < CLEAN || rec > FAULT_LOCK ||
            word != journal_word(i,rec)) return UNKNOWN;
        if (i == 0 ? rec != CLEAN :
            !((prev == CLEAN && rec == PENDING) ||
              (prev == PENDING && rec != PENDING))) return UNKNOWN;
        prev = rec;
        *next = i + 1;
    }
    return prev;
}

enum record journal_read(const struct flash *f)
{
    uint16_t next;
    return scan(f,&next);
}

bool journal_append(const struct flash *f, enum record rec)
{
    uint16_t next;
    enum record prev = scan(f,&next);
    if (next >= f->count || rec < CLEAN || rec > FAULT_LOCK) return false;
    if (rec == PENDING) {
        if (prev != CLEAN || next + 1 >= f->count) return false;
    } else if (prev != PENDING) return false;
    return f->put(next,journal_word(next,rec)) && journal_read(f) == rec;
}
