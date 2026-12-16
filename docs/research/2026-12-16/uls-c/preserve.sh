set -eu
for lang in py ts js java rs; do
    for stage in stage unprotected guarded; do
        git -C "session/$lang/$stage" bundle create "$PWD/receipts/$lang/$stage.bundle" main
    done
    mkdir "receipts/$lang/logs"
    for file in session/"$lang"/work/*-run/*.log; do
        [ -f "$file" ] || continue
        cp "$file" "receipts/$lang/logs/$(basename "$(dirname "$file")")-$(basename "$file")"
    done
done
