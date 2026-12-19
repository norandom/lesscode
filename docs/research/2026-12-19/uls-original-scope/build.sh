set -eu
date -Iseconds > /trial/started
lib=native/target/debug/deps/liblesscode_core-4a7539b6cb00858b.rlib
echo "c949264ca7d3484b7478c0f440515bb005b9a7ba51c7c6f06afe1501ae3531de  $lib" | sha256sum -c -
echo "bdf2007e9fa5642c461dca44da21983306a018b22eedb35a1a93b8715d906676  /core/lesscode-core" | sha256sum -c -
rustc --edition 2021 --extern lesscode_core="$lib" -L dependency=native/target/debug/deps "$(dirname "$0")/inspect.rs" -o /trial/inspect
sha256sum /trial/inspect
