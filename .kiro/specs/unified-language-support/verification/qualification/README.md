# Repeating the release checks

Use the [migration setup](../migration/README.md) with its verified
archives, the same offline container, project tools and installed binary.
Keep both frozen Git histories under /trial and use a disposable directory
for each history. Work from /trial. Set QKIT to this directory inside
the container and OBS to its sibling observed directory. For the distribution
matrix, save the migration projects script's stdout as distributions.json.

1. Run `sh "$QKIT/queue.sh" "$snapshot" > distributions/queue.json` using
   the Java inventory snapshot. Run `python3 "$QKIT/operations.py"`. The
   Java split is an additional diagnostic with a narrower test hierarchy.
   Only measure with the actual reported scope digest. Analysis and mutant
   generation for one file do not imply a complete scope. The file count
   under each output directory measures written mutation files.
2. Run `python3 -B "$QKIT/bindings.py" binding-replay`. Check the 40
   source sets against archived source hashes before comparing bindings.
   Run the nextest selection below in native. These tests replay worker
   captures from R418 and R419 and challenge their order and completeness.
   They do not execute the old workers again.
3. Run `python3 "$QKIT/upstream.py"` before adding the regressions.
   Preserve test bytes, the original fault and the historical equivalent.
   Use [the Group C recipes](../observed/README.md) for all five small
   histories under final/controls with EXPECTED=0. Keep one log for
   each language in that directory. Use the same binary for all arms.
4. For js and py, repeat the original protected histories and positive
   controls below. The existing pinned tests are identical on both arms
   of each positive control. The original fault histories retain the
   actual test change. Use a fresh clone for replay and leave its private
   selection local. Run the stale control only on the replay copy.
5. Repeat the ten [crossing checks](../crossing/README.md) using final/bin/lesscode-core in place of bin/lesscode-core and save the audit as
   final/repeated.json. Run dirty.py from the base repository. Run
   `python3 "$QKIT/rename.py" > upstream/js/rename.stdout` and
   `python3 "$QKIT/audit.py"`. The audit checks each ledger against
   its selected attempt and compares exact source bytes with the
   independently executed upstream variants.
6. From the repository root run `python3 "$QKIT/cost.py" REVISION` with
   the candidate commit. The script compares Git objects independently
   of working files and local caches. It reads all tracked blob sizes,
   counts physical Rust lines including inline tests and reports textual
   changes for the engine, fixtures, model, tools, scripts and skills.
   The report itself and later trial data are outside that revision.

```sh
cargo nextest run --locked --lib -E 'test(/effect_replay|adapters::binding|adapters::effects|import_trace/)'
```

```sh
set -eu
core=/trial/final/bin/lesscode-core
export EXPECTED=0
for key in js py
do
    python3 "$OBS/real.py" "$core" "$key" final/originals > "final/real-$key.log" 2>&1
    for arm in unchanged equivalent
    do
        POSITIVE=$arm python3 "$OBS/real.py" "$core" "$key" "final/fixed-$arm" > "final/fixed-$arm-$key.log" 2>&1
    done
    python3 "$OBS/replay.py" "$core" "/trial/final/originals/$key" "/trial/final/replay-$key" > "final/replay-$key.log" 2>&1
    CASE=$key python3 "$QKIT/stale.py" >> "final/replay-$key.log" 2>&1
done
```

Source projects, runtime prerequisites and the two historical Git
fixtures are required. The compact reports omit private attempt
selection. They cannot authorize record or guard on another checkout.
