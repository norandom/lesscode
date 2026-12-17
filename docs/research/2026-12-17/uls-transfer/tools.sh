set -euo pipefail
cd "$W"
mkdir -p tools/jars cargo/registry kit
cp "$HOME/.nvm/versions/node/v24.22.1/bin/node" tools/
cp "$(command -v cargo-nextest)" tools/
cid=$(docker create sha256:a23dfdaf46f0fed2a5332565fe504fc02cfe0149ca68f6a58722ab96020cf68d)
docker cp "$cid:/opt/java/openjdk" tools/openjdk
docker rm "$cid"
bash "$P/packages.sh"
bash "$L/uls-b/fetch.sh"
for path in commons-codec/commons-codec/1.16.1/commons-codec-1.16.1 commons-io/commons-io/2.16.1/commons-io-2.16.1 org/hamcrest/hamcrest/2.2/hamcrest-2.2 org/junit/platform/junit-platform-console-standalone/1.10.2/junit-platform-console-standalone-1.10.2; do
    curl -fsSL --max-time 40 "https://repo.maven.apache.org/maven2/$path.jar" -o "tools/jars/${path##*/}.jar"
done
grep -E '  (tools/(node$|openjdk/|jars/)|deps/.*\.tgz)' "$L/uls-c/tools.sha256" | sha256sum -c -
