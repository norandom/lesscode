# R209: `step set-pdf` prints a set with a browser that is already there, on Windows with Edge and on Linux with Chromium; as root in a container Chromium needs a switch the tool does not give

- Report date/time and timezone: 2026-11-30, about 12:35 Europe/Berlin
- Execution interval: 2026-11-30, about 12:00 to 12:35, from the clock (commits `ad326ed` at 12:03,
  `68df87e` at 12:07, `4113784` at 12:10, `a973874` about 12:28, then the group's checks)
- Status: completed
- Spec: [report-set](../../../.kiro/specs/report-set/tasks.md), task group 7 (tasks 7.1 to 7.4), as amended
  and approved on 2026-11-27
- Hypothesis ID and predecessor: the PDF by command in the prototype gate, G5 and G6 of
  [R200](../2026-11-27/01-report-set-prototype-gate.md); the command that makes a set, [R208](03-step-set.md)
- Type: exploratory (implementation against stated expectations)

## Decision

The tool now writes the PDF of a set. `lesscode-core step set-pdf <set.json> --out <report.pdf>` reads and
checks the set, finds a Chrome, Chromium or Edge that is already installed, and prints the set's page
without a window and within a time limit. It ends with 0 and prints where the PDF is. It ends with 3 for a
refused set or a file in the way, and with 2 when no browser is found or no PDF was made in time. In
both of those cases it writes nothing.

The same command printed the fixed set of six refactorings on Windows with the installed Edge (1.6 s, 21
pages) and on Linux with Debian's Chromium in a container without a network (2.5 s, 22 pages). In both
PDFs the text holds the count of functions of all eight drawings and every name along their rims. It
holds no text of the page's controls.

A browser that never finishes is stopped at the limit with everything it started: 17 processes of Edge
and 10 of Chromium while they ran, none after. The "can fail" point of task 7.2 did not fire. The command
runner of core stops a whole process tree on both systems.

One thing was found on the way. As root in a container, Chromium exits at once unless it is given
`--no-sandbox`. The tool gives no such switch and should not give one by itself. It now passes on the
browser's last line of output when no PDF is made, so the reason can be read. The documentation of task
8.2 has to say this. Group 8 (the example and the documentation) may start.

## Hypothesis and falsification

Expected, as the tasks state them:

1. 7.1: `find` takes the path given, then `LESSCODE_BROWSER`, then the six names on the search path, then on
   Windows the usual places. When none is found, the answer lists what was looked for and where.
2. 7.2: with stand-in programs, on Windows and in a Linux container: a PDF that appears is moved into
   place; a program that writes nothing leaves no file; one that never ends, with a child of its own, is
   stopped at the limit and neither process is left; no profile directory is left in any case.
3. 7.3: through the binary with a stand-in browser: each exit code (0, 3, 2) with its message, and nothing
   written except at the place named.
4. 7.4: with a real browser, on Windows (installed Edge) and once on Linux in a container with Chromium and
   no network: the PDF of a set holds the count of functions of every drawing, the names along the rims, no
   control's text and the folded table; where no browser is found, the check is skipped and says why. No
   container, network or image of the task is left.
5. The existing checks pass on Windows and on Linux.

Rejected if any test above fails, if a process or a directory of the browser is left, or if an existing test
or browser check changes.

## Frozen inputs and method

- The set: `native/page/set-six.json`, the fixed set of six refactorings with eight drawings (task 2.1). The
  example of task 8.1 does not exist yet (deviation 6).
- The stand-in browser: the example `native/examples/stand_in_browser.rs`. A test copies it under the name of
  what it should do: write a whole PDF, write half of one, write nothing, or hang with a child of its own.
- The real browsers: Edge 158.0.4370.45 at `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`,
  found by the tool in its usual place; Chromium 156.0.8078.108 of Debian 12, found on the search path.
- The Linux run: [docs/experiments/report-set/pdf/](../../experiments/report-set/pdf/run.ps1). A `build`
  service (`rust:1.98.1-bookworm`) builds the core and the binary of the PDF tests into a volume. A `print`
  service (Debian 12 with Chromium and poppler, from the gate's Dockerfile) has no network. It runs the
  command, the real-browser tests and `pdftotext` on both PDFs.
- What the PDF must hold comes from the page itself: `page-record.mjs` opens the page with the print mark in
  Playwright and reads each drawing's caption, the names along each rim, the controls' text and every folded
  part.
- Checks: cargo-nextest, Playwright with Chromium from `D:\BuildArtifacts\playwright`, clippy, rustfmt, the
  complexity budgets, Dagger against Docker Desktop for Linux.

## Evidence and results

Evidence directory: `D:\BuildArtifacts\lesscode\report-set-group7\`.

| Expectation | Seen | Where |
| --- | --- | --- |
| 1. Finding a browser | Held: the path given before the variable, the variable before the search path, an empty variable passed over; on the search path the order of the names before the order of the directories; the search path before the usual places; when none is there, the six names and each usual place, in order; a path given or named that is not there is the only one tried | `dashboard::pdf` unit tests (4); `ad326ed` |
| 2. Driving under a time limit | Held on Windows and on Linux (Dagger, tree of `68df87e`, 4 of 4): the PDF moved into place and the profile directory, beside the PDF's place, removed; nothing left after nothing or half a PDF; the stand-in and its child stopped at 3 s, neither left; a program that does not start leaves nothing | `tests/report_set_pdf.rs`; `68df87e`; `dagger-7.2/` |
| 3. `step set-pdf` | Held: 0 with "The PDF is at …" and only the PDF in the output directory, the set unchanged; 2 for nothing in 30 s and for a hang stopped at 2 s; 2 for a browser given that is not there and for none found, with all six names listed; 3 for a set of a newer format (naming `schema`), a file in the way (kept), the set named as the place even with `--force`, and `--seconds 0`; `--force` writes over | `tests/report_set_pdf.rs` (4 more); `4113784` |
| 4. A real browser | Held, with two limits below. Table under this one | `7.4/result.json`; `a973874` |
| 5. Existing checks | Windows: nextest 661 passed, 1 skipped (645 before the group, 16 new); browser 78 passed, unchanged. Linux: below | `group7-nextest.log`, `group7-browser.log` |

The real browsers, from `7.4/result.json`:

| | Windows | Linux |
| --- | --- | --- |
| Browser | Edge 158.0.4370.45 | Chromium 156.0.8078.108, Debian 12, no network |
| `step set-pdf` on the set of six | exit 0, 1.6 s | exit 0, 2.5 s |
| Pages, bytes | 21, 1,811,774 | 22, 1,861,503 |
| Count of functions of the 8 drawings in the text | 8 of 8 | 8 of 8 |
| Captions whole in the text | 4 of 8; 7 of 8 up to their last word | 1 of 8 |
| Names along the rims (20 names, 41 places) | all, as often as the drawings carry them | all |
| Text of a control ("Load another set", "Save as PDF") | none | none |
| Folded parts of the page | none in the page (see limit 2) | none in the page |
| A page that never finishes, stopped at 6 s | 17 processes while it ran, 0 after | 10 while it ran, 0 after |
| Browser processes after the command | none in the directory beside the PDF | `pgrep chromium`: 0 |

A caption stands under each drawing, and two drawings stand side by side. Where a caption takes two lines,
the text read from the PDF puts the second line after the neighbour's first. On Windows the last word moves.
With the wider DejaVu font of the container, "cross-file call edges" breaks at its hyphen. The numbers stay
in the text. This is how the gate saw it (R200, G5).

Attempts of 7.4, kept: the first container build failed because the core takes in `.kiro/vocabulary.toml`
and only `native/` was mounted (`7.4-attempt1/`). In the second, Chromium ended after 0.1 s without a PDF
(`7.4-attempt2/`). Started by hand in the image, it said "Running as root without --no-sandbox is not
supported". The compose file had set `CHROMIUM_FLAGS` in the environment, but Debian's launcher empties
that variable and reads its switches from `/etc/chromium.d/`. The image now adds the switch there. The
tool's message then said nothing more than "ended without a whole PDF". It now ends with "; it said: " and
the browser's last line, and a stand-in test checks that.

Linux through Dagger on `a973874`: overall 0 in 542 s, every check 0, 660 passed and 1 skipped, model
workspace 85 passed (`dagger-group7/`, `dagger-group7.log`). Windows runs one test more, as in groups 3 to 6.
The Rust image has no browser. There the two real-browser tests return at once (0.02 s) and count as
passed.

Budgets: 112 files within, 7 disposed, none exceeded (`group7-budgets.json`). `dashboard/pdf.rs` (new) 92
logical units and 1,950 tokens; `step/set_pdf.rs` (new) 35 and 730.

## Limits and interpretation

Deviations, for the owner to accept or reverse:

1. **The browser's directory stands beside the PDF's place, not in the command's working directory.** It
   holds the profile and the print and is removed in every case. The PDF's place is known to be writable,
   and the working directory may be a repository or a directory the person cannot write to.
2. **Two more switches**: `--disable-background-networking` and `--disable-component-update`, so that the
   browser does not fetch anything on its own while it prints (Requirement 7.3).
3. **A whole PDF is taken whatever the browser's exit code.** Whole means it begins with `%PDF` and ends
   with `%%EOF`. The gate did the same on Windows.
4. **The browser's last line of output is in the message** when no PDF is made. The design does not name
   it. It came from the Linux attempt above.
5. **The text of the PDF is checked by poppler in the recorded run, not in the Rust test.** The crate has no
   PDF reader, and the browser compresses the text. The real-browser test checks a whole PDF, the exit code,
   the printed place and that nothing else is left.
6. **The real browsers print the fixed set of six, not the example's set.** The example comes with task
   8.1, whose check can print it again.
7. **"The folded table" has nothing to show.** No page of a set has a folded part: the four fixed sets give
   0 `details` and 0 tables of faults per function (`7.4-other-sets/`). This is the restructure of R202, and
   the page's own check says so ("The set page has no folded part of its own"). That `#print` opens folded
   parts stays shown by the browser check of task 2.3 with a probe.

Other limits:

- As root in a container, Chromium needs `--no-sandbox`. The tool gives none. The person's container
  has to, as this run's image does, or Chromium must run as a user with its sandbox. Task 8.2 has to
  say this.
- Requirement 7.4 asks that the documentation name the browsers and how to point the tool at one. This is
  left to task 8.2. The command's own help names them already.
- A real-browser test without a browser says why on standard error and counts as passed. nextest shows
  that line only with `--success-output`, so the Linux log of Dagger does not hold it. A run without a
  browser cannot be told from one with a browser by the summary alone.
- The Linux run was once, in Debian 12's Chromium. Chrome and Edge on Linux and macOS were not run.
- The two process counts look at command lines that name the PDF's directory. A browser process that does
  not carry the profile path in its command line would not be counted. On both systems the count was above
  0 while the browser ran.
- The validation was inline, by the agent that wrote the code.

## Tool/spec consequence and next gate

- Group 8: the example with its three widths and its PDF (8.1); how to make a set, the three formats, the
  browsers and the switch a container needs (8.2).
- The seven deviations are for the owner, with those of R204 to R208.

## COBESY check

The result comes first, then the one finding that changes what a person must do (the switch in a
container). Each expectation has its test, commit and evidence path. The failed attempts stand with their
cause. The criterion that has nothing to check is named, not counted as held.
