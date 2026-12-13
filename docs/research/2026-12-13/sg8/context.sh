set -eu
cp madler/zlib/adler32.c adler32.c
cp google/googletest/googletest/src/gtest-filepath.cc filepath.cc
gcc -std=c11 -I madler/zlib -fsyntax-only adler32.c
g++ -std=c++17 -I google/googletest/googletest/include -fsyntax-only filepath.cc
gcc -std=c11 -I madler/zlib -E adler32.c >c.i
g++ -std=c++17 -I google/googletest/googletest/include -E filepath.cc >cpp.i
for lang in c cpp; do
  awk '/^# [0-9]+ /{keep=($3=="\"adler32.c\""||$3=="\"filepath.cc\"");next} keep' "$lang.i" > "$lang.body"
done
