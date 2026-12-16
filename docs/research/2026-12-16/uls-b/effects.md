# B3 · Six equal errors with different state

All 47 [batches](runs.tar.xz) exited 0. The expected application errors
were caught inside each observer. [The offline audit](audit.py) reproduced
the [six pairs and five dispatch contrasts](observations.tsv). The
observers, cases and expected differences preceded execution. The audit
implementation followed the samples. No retries or timeouts.

| Target and source path in cases/ | How the binding was established for this configuration | First relevant effect on the failing input and observation after the error |
| --- | --- | --- |
| py/src/itsdangerous | serializer.py:7 and :336 select encoding.py:11 over src/observe.py:6. The profile enters encoding and signer.py:244. | At entry to loads and unsign, tell() was already 3 or 0. The same BadSignature left it there. The valid value 7 also consumed 29 versus 0 bytes. The getvalue edit depends on BytesIO. |
| ts/src | v4.ts:15. resolution selects rng.ts:6 over rng-browser.ts:9. The emitted v4.js drops the type imports. The refill stack reaches emitted/src/rng.js. | Writes at v4.ts:21–22 set indices 6 then 8 before checking the buffer. After RangeError the caller sees 64 and 128 versus 0 and 0. The destination stayed zero. |
| js/src | v4.js:7. The explicit relative import selects rng.js:6 over rng-browser.js:9 in the imposed ESM scope. The refill stack reaches src/rng.js. | Writes at v4.js:10–11 precede copying to a frozen array. The same TypeError leaves the two observed bytes changed versus unchanged. |
| java/src/main/java/org/apache/commons/csv | The bytecode for Lexer:107 selects ExtendedBufferedReader:75. Descriptors distinguish read() from read(char[], int, int). The reader is final. | LexerTest:200 supplies the input. After consuming a and the comma, position is 2. At EOF, read():143–151 updates the line counter and position before Lexer:386 throws. Removing the position increment changes the package observation from 5 to 4. Independently removing the line increment changes CSVParser.getCurrentLineNumber() from 1 to 0. |
| rs/src | bits.rs:10 imports Mode. In push_header:324 MIR selects types.rs:217 on Mode over observe.rs:10 on Other. | For Micro(2), the indicator is one bit. After its write the three-bit length cannot hold 8. After DataTooLong, len and into_bytes return 1 and [128] versus 0 and []. A still yields ten bits. |

The valid uuid output also changes on omission. The direct rng binding
uses the pool refill under a deterministic stub. The invalid case supplies
its own aliased array and bypasses rng. These observations concern two
paths through v4. Do not combine them into one dynamic call. The Java
position case uses a package observer. A public line check alone misses
that edit. Omitting the line increment also affects the valid record.

For each language the expanded run reproduced the sample as an exact
stdout prefix. Changing only the provider for the repeated operation
made the Python load return 7, changed the first uuid byte from 0 to 1
in each runtime, replaced strict EOF with reader failure, or replaced
DataTooLong with UnsupportedCharacterSet. The last Rust case uses a
function pointer. No feature or trait was changed. The dispatch sites
are serializer.py:341, the two v4 rng expressions, the JDK reader behind
the CSV parser and observe.rs:18. The choice of alternate providers
is a harness intervention. It exposes possibilities outside one sample.

All 21 plain and traced stdout pairs matched. The blank-line edit and
fresh original reproduced public output and trace in each language.
The checker distinguishes reversed error and subsequent read events
and marks a missing read incomplete for all six pairs. This check is
local to the research comparator. Marker order is read within a stream.
We do not infer ordering by merging stdout and stderr. The Rust compiler
warned about a lifetime in optimize.rs:101. Node's pool refill stack is
an intentional observation. Neither was an application failure.
