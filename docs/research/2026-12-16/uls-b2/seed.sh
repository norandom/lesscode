set -eu
mkdir seed
for pair in original:330 alias:331 rebound:332; do
    variant=${pair%:*}
    line=${pair#*:}
    dest=/trial/seed/$variant
    cd /trial/variants/$variant
    status=0
    timeout 30 /trial/core deconvolute discover --lang python --root . --source-root src \
      --file src/itsdangerous/serializer.py --function loads --line "$line" --test-root tests \
      > "$dest.out" 2> "$dest.err" || status=$?
    echo "$status" > "$dest.status"
done
