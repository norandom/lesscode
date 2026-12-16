set -eu
for lang in py ts js java rs; do
    for arm in base equivalent restored fault line; do
        if [ "$arm" = line ] && [ "$lang" != java ]; then continue; fi
        echo "$lang-$arm $(cat /proc/sys/kernel/random/uuid)"
    done
done
