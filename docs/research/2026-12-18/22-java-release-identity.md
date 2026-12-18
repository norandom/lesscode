# R353 · Java 4.4 release identity

- Written and executed: 2026-12-18 UTC
- Status: stopped before execution on exact-byte identity
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#java-release-identity)
- Hypothesis: [frozen protocol](uls-java-build/protocol.md), following [R352](21-java-component-selection.md)
- Type: preregistered

## Decision

**Revise.** The Apache Commons Collections 4.4 release tag at commit `cab58b3a8093a2f6b84f12783a3fb358747310f7` has `pom.xml` and both source and test trees, but 538 of its 543 Java files differ byte for byte from the frozen Maven source and test jars. The difference is CRLF in the jars versus LF in the release archive. All 543 files have equal bytes after CRLF-to-LF normalization. The frozen protocol required exact equality, so no Maven image was pulled and no test ran. This result identifies a reversible source mapping, not an executed Java path.

## Hypothesis and falsification

The build root should correspond exactly to the Maven jars. Any mismatched source or test bytes would stop execution. That condition fired. A new protocol may explicitly bind original hashes and the line-ending transform before running the build; the current result cannot silently change its identity rule.

## Frozen inputs and method

The [release archive](uls-java-build/release.tgz) was downloaded from the exact [Apache GitHub commit](https://github.com/apache/commons-collections/tree/cab58b3a8093a2f6b84f12783a3fb358747310f7). Its SHA-256 is `2c62459ed41204b15417d0dc484f358c5be64999eeca3f6da47b11b36df5ffbb`. The pinned R347 Maven source and test jars were reused unchanged. Every `.java` path in both jars was compared to `src/main/java` or `src/test/java` in the release archive. The [full identity receipt](uls-java-build/identity-all.json) preserves both raw SHA-256 values and raw and normalized equality for each path. The [summary](uls-java-build/identity.json) records the first failed condition.

## Evidence and limits

All 326 source and 217 test Java paths were present. Five matched raw bytes. All 543 matched after CRLF-to-LF normalization. The release tree contains a Maven build root and declares Java source level 1.8. No Maven dependency, image or target test was executed. The source mapping is strong enough to motivate a bounded normalized-byte protocol, while exact-byte claims remain false for this archive pair. Java's native missed test edge from R352 also remains open.

The download and comparison stayed within the budget. The compressed retained archive is 662 KiB. No new project dependency, production edit or external push. The feature gate remains revise.

## COBESY check

The failed exact comparison is reported ahead of the normalized observation. Every file's two hashes are retained. The next protocol can be falsified by any non-line-ending difference, failed build or unbound loaded class.
