set -eu
export LC_ALL=C
date -u
(cd /trial && sha256sum -c /probe/inputs.sha256)
for tree in googletest zlib; do
  mkdir "$tree"
  tar -xf "/trial/$tree.tgz" -C "$tree" --strip-components=1
done
mkdir llvm
for deb in /trial/llvm/*.deb; do dpkg-deb -x "$deb" llvm; done
export PATH="$PWD/llvm/usr/bin:/usr/bin:/bin"
export LD_LIBRARY_PATH="$PWD/llvm/usr/lib/x86_64-linux-gnu"
clang++-14 --version
jq --version
. /probe/extract.sh
jq -s --rawfile src "$src" -f /probe/binding.jq original.json > original.binding
jq -s --rawfile src value.cc -f /probe/binding.jq value.json > value.binding
cat original.binding value.binding
reference() { jq -e '. == {declarations:1,uses:1,declaration:273,type:"const testing::internal::FilePath &",dereference:true,receiver:287,bound:true}' "$1"; }
reference original.binding
if reference value.binding; then exit 1; else test "$?" -eq 1; fi
jq -e '.type=="const testing::internal::FilePath" and .bound and .declaration==273' value.binding
io=$z/contrib/iostream3
jq -se --rawfile src "$io/zfstream.cc" '
  [ .[] | select(.name=="open" and .loc.line==51)
    | recurse(.inner[]?) | select(.kind=="CallExpr")
    | .inner[0] | recurse(.inner[]?)
    | select(.referencedDecl.name=="gzopen" and .referencedDecl.kind=="FunctionDecl")
    | {line: ($src[:.range.begin.offset]|split("\n")|length), type:.type.qualType}]
  == [{line:67,type:"gzFile (const char *, const char *)"}]' stream.json

cc() { clang-14 -I"$z" -std=c11 -DHAVE_UNISTD_H -D_POSIX_C_SOURCE=200809L "$@"; }
cpp() { clang++-14 -std=c++17 -I"$z" -I"$io" "$@"; }
for unit in adler32 crc32 deflate infback inffast inflate inftrees trees zutil compress uncompr gzclose gzread gzwrite; do
  cc -c "$z/$unit.c"
  ar rcs partial.a "$unit.o"
done
cc -c "$z/gzlib.c" /probe/wrapper.c
cpp -c "$io/test.cc" "$io/zfstream.cc" /probe/missing.cc
nm -u zfstream.o | grep ' U gzopen$'
nm gzlib.o | grep ' T gzopen$'
if cpp test.o zfstream.o partial.a -o incomplete 2> link.log; then exit 1; fi
grep 'undefined reference.*gzopen' link.log
cp partial.a complete.a
ar rcs complete.a gzlib.o
cpp test.o zfstream.o complete.a -o ordinary
cpp test.o zfstream.o wrapper.o complete.a -Wl,--wrap=gzopen -o traced
cpp missing.o zfstream.o wrapper.o complete.a -Wl,--wrap=gzopen -o missing
printf 'The quick brown fox sidestepped the lazy canine\n1.3\nPlan 9\n' > expected
for app in ordinary traced; do
  mkdir "$app.run"
  (cd "$app.run" && "../$app" > stdout 2> calls)
  for n in 1 2; do
    gzip -dc "$app.run/test$n.txt.gz" > decoded
    cmp expected decoded
    sha256sum decoded
  done
  sha256sum "$app.run/stdout"
done
cmp ordinary.run/stdout traced.run/stdout
test ! -s ordinary.run/calls
test ! -e absent.gz
./missing 2> missing.log
test ! -e absent.gz
cat traced.run/calls missing.log > opens
cat opens
diff -u - opens <<'END'
test1.txt.gz w ok
test1.txt.gz r ok
test2.txt.gz w ok
test2.txt.gz r ok
absent.gz r failed
END
date -u
