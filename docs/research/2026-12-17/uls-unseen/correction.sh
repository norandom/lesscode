set -eu
sed -i 's/let pack=embedded(lang)/let pack=\&embedded(lang)/' "$W/source/native/src/inventory.rs"
