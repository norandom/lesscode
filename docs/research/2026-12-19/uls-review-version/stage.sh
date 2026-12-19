set -euo pipefail
: "${V:?R416 stage with R420 sources}" "${U:?R420 kit}" "${J:?R421 kit}"
date -Iseconds > "$V/start352"
cd "$V"
python3 -B "$J/version.py"
for l in py js;do
  h="$V/new-$l"
  mkdir -p "$h/raw"
  cp -r "$l-clean" "$h/$l"
  cp -r "$l-clean" "$h/"
  cp inputs.py probe.py images.txt capture_worker.py watch.cjs oracle.json added-test.js "$h/"
  cp "$J"/run.py "$h/"
  sed -e 's/schema=1/schema=int(os.getenv("SCHEMA","2"))/' \
      -e "s/observer_source=metadata/observer_source=('capture_worker.py' if f.py else 'watch.cjs')/" \
      -e "s/projection=f.source/projection='oracle.json'/" \
      -e "s/str(work)\],rc)/str(work)],rc,env=env)/" "$U/execute.py" > "$h/execute.py"
  sed "/ledger.write_bytes(row or /c\    ledger.write_bytes(row or (result/'first.ledger').read_bytes())" "$U/readers.py" > "$h/readers.py"
done
bash "$U/build.sh" 352
sha256sum core oracle.json native/src/step/{attempt,plan,check,declaration,evidence,publication}.rs native/src/adapters/driver/{run_command,selected}.rs > evaluated352
