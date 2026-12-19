# The full root hits the file count limit. Keep all production packages,
# separate the two largest subtrees, and trace the queue test hierarchy.
set -eu
cd /trial/projects/sources/java
pkg=org/apache/commons/collections4
env -i PATH=/absent /trial/final/bin/lesscode-core deconvolute discover \
    --reviewed --root . --lang java --expect-snapshot "$1" \
    --file "main/$pkg/queue/CircularFifoQueue.java" --function add \
    --source-root main --source-root "main/$pkg/functors" --source-root "main/$pkg/iterators" \
    --test-root "tests/$pkg/queue" --test-root "tests/$pkg/collection" \
    --reference "tests/$pkg/AbstractObjectTest.java" --reference "tests/$pkg/CollectionUtilsTest.java"
