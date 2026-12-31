#ifndef HV_JOURNAL_H
#define HV_JOURNAL_H
#include "hv_control.h"
/* Private page of 64-bit doublewords. Blank or damaged page inhibits J1.
   Provision slot 0 with journal_word(0,CLEAN) only during cell service. */
struct flash {
    uint16_t count;
    bool (*get)(uint16_t index, uint64_t *value); /* false on ECC error */
    bool (*put)(uint16_t index, uint64_t value);   /* one blank slot */
};
uint64_t journal_word(uint16_t index, enum record rec);
enum record journal_read(const struct flash *);
bool journal_append(const struct flash *, enum record rec);
#endif
