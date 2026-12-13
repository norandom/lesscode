#include "zfstream.h"
int main() {
    gzifstream input;
    input.open("absent.gz");
    return input.fail() && !input.is_open() ? 0 : 1;
}
