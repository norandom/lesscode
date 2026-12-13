#include <stdio.h>
#include "zlib.h"

gzFile __real_gzopen(const char *, const char *);
gzFile __wrap_gzopen(const char *name, const char *mode) {
    gzFile result = __real_gzopen(name, mode);
    fprintf(stderr, "%s %s %s\n", name, mode, result ? "ok" : "failed");
    return result;
}
