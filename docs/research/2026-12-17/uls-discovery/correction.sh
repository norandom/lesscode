set -eu
sed -i 's/embedded(lang)?/embedded(lang).map_err(|e| e.to_string())?/' "$W/source/native/src/inventory.rs"
