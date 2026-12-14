#include "zlib.h"
#include <cassert>
#include <climits>
#include <cstdint>
#include <cstdio>
#include <cstdlib>

int main(int argc, char **argv) {
    static_assert(CHAR_BIT == 8 && sizeof(unsigned long) == 8 &&
                  sizeof(unsigned int) == 4 && sizeof(unsigned short) == 2);
    assert(argc == 2);
    auto x = static_cast<std::uint32_t>(std::strtoul(argv[1], nullptr, 16));
    Byte input[]{0x78, 0x20, Byte(x), Byte(x >> 8), Byte(x >> 16), Byte(x >> 24)};
    Byte output{};
    z_stream stream{};
    assert(inflateInit(&stream) == Z_OK);
    stream.next_in = input;
    stream.avail_in = sizeof input;
    stream.next_out = &output;
    stream.avail_out = 1;
    auto status = inflate(&stream, Z_NO_FLUSH);
    assert(status == Z_NEED_DICT && stream.avail_in == 0 && stream.total_out == 0);
    std::printf("%08lx\n", stream.adler);
    assert(inflateEnd(&stream) == Z_OK);
}
