set -eu
cd /trial
echo '5def71f04f8df16e633c084f611a7cd9fbe633cd87d5016e980ee18949e769b5  z3/usr/bin/z3' | sha256sum -c -
test "$(z3/usr/bin/z3 -version)" = 'Z3 version 4.8.12 - 64 bit'
core --version
