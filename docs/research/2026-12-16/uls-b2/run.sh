# Run inside the Rust image, in /trial with the study sources at /kit.
set -eu
export HOME=/trial CARGO_HOME=/trial/cargo CARGO_INCREMENTAL=0 CARGO_PROFILE_DEV_DEBUG=0
export CARGO_NET_OFFLINE=true LC_ALL=C.UTF-8
case "$1" in
    prepare)
        cp /kit/consumer.rs native/examples/
        python3 /kit/variants.py
        python3 /kit/inputs.py > requests.jsonl
        find cases results variants native .kiro deps core node inputs.sha256 requests.jsonl \
          -type f | LC_ALL=C sort | xargs sha256sum > frozen.sha256
        ;;
    build)
        sha256sum --quiet -c frozen.sha256
        cd native
        timeout 600 cargo +1.98.1 build --locked --offline --example consumer -j 6
        sha256sum target/debug/examples/consumer
        ;;
    compare)
        sha256sum --quiet -c frozen.sha256
        timeout 30 native/target/debug/examples/consumer < requests.jsonl > replies.jsonl
        ;;
    variants)
        sha256sum --quiet -c frozen.sha256
        sh /kit/variants.sh
        ;;
esac
