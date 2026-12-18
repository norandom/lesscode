# R354 · Java normalized identity and actual test

- Written and executed: 2026-12-18 UTC
- Status: bounded execution passed with stream warning
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#java-normalized-build)
- Hypothesis: [frozen protocol](uls-java-normalized/protocol.md), following [R353](22-java-release-identity.md)
- Type: preregistered

## Decision

The pinned Apache Commons Collections 4.4 release root ran its actual `CircularFifoQueueTest` against source and test text mapped to the frozen Maven jars by an explicit CRLF-to-LF transform. Maven exited zero and Surefire reported 52 tests, zero failures, zero errors and zero skips. Class-load output located the test in `target/test-classes` and the target in `target/classes`. This supports one reviewed Java execution path. It does not repair R352's native missed test edge or qualify the installed Java workflow. The feature gate remains **revise**.

## Hypothesis and falsification

All 543 jar Java paths should match the release tree after only CRLF-to-LF normalization, and the release Maven test should load its own built target class. Any other difference, failed build, absent report or loaded class outside the reviewed build would stop the claim.

## Frozen inputs and method

The exact [R353 release archive](uls-java-build/release.tgz) was reused at SHA-256 `2c62459ed41204b15417d0dc484f358c5be64999eeca3f6da47b11b36df5ffbb`. The pinned R347 Maven source and test jars were reused unchanged. The [identity receipt](uls-java-normalized/evidence/normalized-identity.json) records raw SHA-256 values for all 543 pairs and confirms equality after the sole CRLF-to-LF transform. The `pom.xml` hash is recorded there. The container was `maven@sha256:e20e4fc05fb5480c884a1f750c362ed0e91aca15cec5736e12796713710ec9b3`, with JDK 8 and Maven 3.9.9. Maven dependencies and build output stayed in a disposable lesscode root. The command was `mvn -q -Dmaven.repo.local=/trial/m2 -Dtest=CircularFifoQueueTest -DargLine=-verbose:class test`. No production checkout file changed.

## Evidence and results

The [Surefire report](uls-java-normalized/evidence/org.apache.commons.collections4.queue.CircularFifoQueueTest.txt) records 52 passing cases. The [XML receipt](uls-java-normalized/evidence/TEST-org.apache.commons.collections4.queue.CircularFifoQueueTest.xml) names the test class and lists `/trial/project/target/test-classes` and `/trial/project/target/classes` first on its test classpath. The [class-load lines](uls-java-normalized/evidence/class-load-lines.txt) locate CircularFifoQueueTest in the former and CircularFifoQueue in the latter. The compiled class files and their hashes are retained in the [evidence folder](uls-java-normalized/evidence/).

The `-verbose:class` output went to Surefire's forked stdout and produced `Corrupted STDOUT` diagnostic lines. Maven still exited zero and wrote the 52-case report. The compressed [raw stream](uls-java-normalized/evidence/class-load.dumpstream.gz) is retained. The diagnostic prevents claiming a clean observation channel, while the named load locations and report support the bounded execution claim. A regular test run without verbose class output would be needed to remove that channel warning.

## Limits and next gate

The one Maven test completed within the eight-minute budget. Scratch reached 72,316 KiB and the dependency cache used 57,920 KiB before cleanup. The Maven image is 512,685,637 bytes and was pulled for this trial; its immutable digest is retained. The release tree and jars differ in line endings as disclosed in R353. There was no mutation control in this protocol and no native receiver-aware binding. Java installed qualification, broader source roles and ordered effects remain open. No new project dependency, production edit or push.

## COBESY check

The raw identities, named report, loaded paths and stream warning are preserved. The claim is restricted to this release build and its actual target test. A non-EOL source difference or an external loaded class would have rejected it.
