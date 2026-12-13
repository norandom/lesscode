#include "zutil.h"
#include <stdint.h>
#include <limits.h>
#include <assert.h>

_Static_assert(CHAR_BIT == 8 && ULONG_MAX == UINT64_MAX &&
               UINT_MAX == UINT32_MAX && sizeof(unsigned long) * CHAR_BIT == WIDTH,
               "unsupported integer widths");
_Static_assert(_Generic(ZSWAP32(0UL), unsigned long: 1, default: 0), "macro type");

uint64_t original(unsigned long x) { return ZSWAP32(x); }
uint64_t clean(unsigned long x) { return __builtin_bswap32((uint32_t)x); }
uint64_t adverse(unsigned long x) { return __builtin_bswap32((uint16_t)x); }

uint64_t dictionary(uint32_t x) {
    Byte in[] = {0x78, 0x20, x, x >> 8, x >> 16, x >> 24};
    Byte out;
    z_stream s = {0};
    assert(inflateInit(&s) == Z_OK);
    s.next_in = in;
    s.avail_in = sizeof in;
    s.next_out = &out;
    s.avail_out = 1;
    assert(inflate(&s, Z_NO_FLUSH) == Z_NEED_DICT);
    assert(s.avail_in == 0 && s.total_out == 0);
    uint64_t id = s.adler;
    assert(inflateEnd(&s) == Z_OK);
    return id;
}
