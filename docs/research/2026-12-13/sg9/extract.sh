set -eu
g=$PWD/googletest/googletest
z=$PWD/zlib
cxx() {
  clang++-14 -std=c++17 -I"$g/include" -I"$z" -fsyntax-only \
    -Xclang -ast-dump=json -Xclang -ast-dump-filter -Xclang "$1" "$2"
}
src=$g/src/gtest-filepath.cc
sed '273s/FilePath\& path/FilePath path/' "$src" > value.cc
cxx FilePath::DirectoryExists "$src" > original.json
cxx FilePath::DirectoryExists value.cc > value.json
cxx gzfilebuf::open "$z/contrib/iostream3/zfstream.cc" > stream.json
