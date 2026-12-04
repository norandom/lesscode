# Design: the model seam

Generated 2026-11-12 (Europe/Berlin) from the approved [requirements](requirements.md).
Revised 2026-11-12 after the [prototype gate](prototype-gate.md) was assessed as `proceed` (R105, R106, R107).
Approved by the owner on 2026-11-12, 20:16. Discovery log: [research.md](research.md).

**Amendment 1, 2026-11-13 (owner decision, requirements Amendment 2).** The component Measure is added:
an indicator of a configured model against a task set, with a verdict on whether the model is good enough
direct, good enough with the repair loop, or not good enough as is. Nothing else in the design changes.

**Amendment 2, 2026-11-13 (as built, tasks 1.1 and 1.2).** Three deviations from the text below, none of
them a change of what a requirement asks:

- Requirement 2.6: no response format is sent to the endpoint. Whether an endpoint accepts one cannot be
  known without a rule per endpoint, and an unknown setting was the commonest refusal in R102. The reply's
  text, with or without a code fence, is checked here against the part of JSON Schema a request uses
  (`type`, `required`, `properties`, `items`). New file `model/src/structure.rs`, component Call.
  `Sent` therefore has no `structure_requested` field.
- `CallError` has a fifth kind of failure, `Unreadable`: the endpoint answered and the reply could not be
  read. `Refused` carries the wait an endpoint stated in a header as the endpoint wrote it.
- `client.rs` offers one attempt, `send`. The call with waiting, notices and the record is built on it in
  `wait.rs` (group 2).

**Amendment 3, 2026-11-13 (as built, task 2.1).** Five points where `wait.rs` says more than the text
below, none of them a change of what a requirement asks:

- `call` lives in `wait.rs`, not `client.rs`. `call_with` is the same call with its time given
  (`Time`: `now` and `sleep`); `call` passes the machine's (`Clock`). Tests give a time that does not
  sleep.
- No wait is shorter than one second. An endpoint that states a wait of nothing would otherwise be asked
  again without a pause, and twice nothing never reaches the limit. The prototype of R106 had this gap.
- The limit counts the time since the call began, refused attempts and pauses together, as the task says.
  A wait that would pass the limit is not made: the call ends before it.
- A record line that cannot be written fails the call with `CallError::Config` naming the path, so the
  postcondition "exactly one record line" is not broken silently.
- `Limits` holds `wait` only; `answer_seconds` comes with task 2.2.

**Amendment 4, 2026-11-14 (as built, task 2.2).** Five points, none of them a change of what a
requirement asks:

- `client.rs` offers a request on its way, `begin` and `Attempt`, whose answer is awaited in steps
  (`answer_within`); `send` is one attempt awaited to its end. The seam ends a slow request itself by
  dropping it at the limit; the library's web timeout is not set, so there is one mechanism and one
  message.
- `Time` has a third part, `answer_within`, which by default waits on the machine's time. A test gives
  one that moves only its own clock.
- The answer limit counts for one request, from the moment it is sent. `NoAnswerInTime` states the limit.
  A refused attempt that is waited out starts a new count.
- The earlier calls whose median counts are the answered requests of this process, each with the time
  from sending to answer, without the waits. A request that failed is not among them.
- The notice comes when a request has run for the expected time and every 30 seconds after that. Its
  tests need a process each (nextest), because the expected time depends on the process's answers.

**Amendment 5, 2026-11-14 (as built, task 3).** Five points where `repair.rs` says more than the text
below, or differs from it:

- `Outcome::Rejected` holds `last: Reply`, not `Option<Reply>`. The loop makes at least one call, and a
  call that returns nothing is a `CallError` and ends in `Failed`; a rejection without a reply cannot
  occur, so no caller has to handle one.
- Every reply is handed to the check, a cut-off one too; the check alone decides. "No reply arrived"
  means a reply whose text is empty. A rejected reply that is empty or did not stop as complete (cut off,
  refused by the model, any other stop) is followed by the request as the caller stated it, not by the
  repair request that may have preceded it. This is what the research tool did in R99.
- A request sent again as it was counts as one of the repairs allowed, so `repairs` bounds the calls:
  at most `repairs + 1`.
- A call that fails ends the loop at once as `Failed`, with the attempts made before it. The loop does
  not retry a failed call; waiting out a refusal is the call's own work.
- `repair_request` is public. It changes the request text only: the request, the rejected reply, the
  reasons as a list. The words are those measured in R99, with "pack" replaced by "answer". The type
  `repair::Attempt` is not re-exported at the crate root, where `Attempt` is the request on its way.

**Amendment 6, 2026-11-14 (as built, task 4.1).** Five points where `protocol.rs` and `main.rs` say more
than the text below, or differ from it:

- `--endpoint-env` may be left out; the default endpoint file is then read, as the launcher's
  `endpoint_file: Option<&Path>` needs.
- A request that states no protocol number is refused like one that states another number.
- A request that cannot be read is answered on standard output too, with
  `{"ok": false, "error": {"kind": "request", …}}`, so a caller always reads one JSON object once the
  command line was usable. A command line that cannot be used writes nothing to standard output.
- The kinds of a failed call are `configuration`, `unreachable`, `refused`, `unreadable`,
  `no_answer_in_time` and `wait_limit`. `configuration` (the endpoint file, a record that cannot be
  written) ends with exit code 2, as the table under Error Handling says; the others with 3.
- The arguments are read by a function of `main.rs`; `clap`, which the design allows, is not a
  dependency.

**Amendment 7, 2026-11-14 (as built, task 4.2).** Six points where `check.rs` says more than the text
below, or differs from it:

- The request is the one the core's `build_prompt` writes for the module of R102, with the target of
  R102 (`written_stmts_max` 6) and an empty surface, and 8,000 output tokens.
- One code fence around the whole reply is removed before `parse_result` (the seam's `unfenced`), so a
  fenced answer is not a reason to reject.
- Between `prepare_candidate` and `evaluate_tier1_static` the reply's files are written to the copy with
  the core's `write_candidate`; a path outside the scope is a rejection with the core's message. Every
  reply gets a copy of its own in the temporary directory, which is removed at the end.
- The report is text on standard output: one line with model, host, calls answered, seconds, tokens and
  waits, then the finding; for a rejection one line per call with the check that rejected it.
- "The model that answered" is the model named in the request (`Sent::model`). `Reply` does not hold the
  name an endpoint returns; if an endpoint answers with another model, the check does not show it.
- `--endpoint-env` may be left out, as for `call`. An unusable endpoint file ends with exit code 2 and
  is also stated on standard output.

**Amendment 8, 2026-11-14 (as built, task 4.3).** Nine points where `measure.rs`, `taskset.rs` and the
`measure` command say more than the text below, or differ from it:

- A task set on disk is a directory with one directory per task. A task's directory is the tree to be
  rewritten, with `task.json` (definitions, scope files, targets; optional contract, language and output
  tokens) and `public-surface.json` beside it. Tasks are taken in the order of their directories' names.
  A supplied set is only read; replies are judged on copies in a temporary directory.
- `Task` and `TaskSet` are as designed. What the core's checks need for a task is held by `CoreCheck`,
  which `taskset::load` and `taskset::built_in` return beside the set; `CoreCheck::judge` is the check
  handed to `measure`. A caller with another check hands in its own function.
- The built-in set lives in `model/tasks/` and is embedded in the binary: `1-total-price` (R102),
  `2-shipping-fee` (a private name and a constant in the surface), `3-discount` (four statements
  allowed), `4-orders` (two writes allowed, the session not allowed in a pure function). The tests hold an
  answer to each that passes and careless answers that the intended check rejects.
- The check command's task is the first of the built-in set, so `check.rs` holds no task of its own. Its
  file is `src/prices.py`; Amendment 7's first point otherwise stands.
- Once more than a fifth of the trials have failed for a reason of the endpoint, the trials left are not
  started and count as not run: no verdict is possible any more, and each could wait out its limit.
- `calls`, `output_tokens` and `seconds` count every answered call of the run, the rejected ones too, so
  the cost per accepted answer includes the answers that were not accepted.
- Quick mode: "good enough so far" needs every trial to have passed, so a trial that did not run gives
  "undecided" at best; "not good enough" is at most two fifths of the trials that ran. `--quick` together
  with `--trials` is refused.
- `--endpoint-env` may be left out. An endpoint file, task set or `--out` file that cannot be used ends
  with exit code 2. `--out` is the one file the command writes outside the temporary directory.
- The command has no `--max-wait`; the default limits apply. It prints nothing between trials.

**Amendment 9, 2026-11-14 (owner decisions after the live runs of group 5: R108, R109, R110).**

- The indicator is a floor, not a ranking. On the built-in set, "good enough direct" and "good enough
  with the repair loop" say that a model can do small steps through this check. The set gave four real
  cases the same verdict (R110) and is kept as it is; it is not meant to tell capable models apart. The
  cost per accepted answer is reported and does not enter the verdict.
- The wait limit stays as designed: the time of refused attempts and the pauses both count. An endpoint
  that holds a call before refusing it (about 130 s on the local endpoint, R109) uses up the limit with
  that time.
- `check` also prints, for an answer that a repair put right, the reasons the earlier answers were
  rejected, one line per rejected call, before its finding.
- Not changed: "still waiting" notices follow the answers already seen in the run and so can appear
  after a few seconds on a fast model.

**Amendment 10, 2026-11-16 (as built, group 7; [R112](../../../docs/research/2026-11-16/01-model-seam-core-on-the-seam.md)).**
Points where the launcher, the receipt and the separation checks say more than the text below, or
differ from it:

- `SeamReply.meta` is the call fact in the receipt's words, not only what the executable reported: the
  mode `seam-1`, `stop_reason`, `usage`, `seconds`, `waits`, `sent`, and the digests of the system text,
  the user text, the request as written to the executable and the reply. `regenerator.rs` passes it on.
  A new turn therefore does not use `request_kwargs` and `hash_set`; those stay for earlier receipts.
- In a new turn's note `sent` is one nested object with only the settings the executable reported as
  sent, `seconds` replaces `elapsed_s`, and `model_sent`, `model_returned`, `seed` and `seed_note` are
  gone (`sent.model` names the model; the seam does not report a name returned by the endpoint). The
  inputs fact lists the output limit, the rollout number, and a temperature only when one was given.
- Every request carries `"purpose": "regenerate"`, which the built `CallRequest` requires.
  `regenerate` asks for no structure; the core's own checks decide.
- `regenerate run` accepts `--effort` and `--thinking-display` and neither sends nor records them. The
  reasoning level is the endpoint file's and appears under `sent`. `--temperature` is sent only when
  given.
- `LESSCODE_MODEL_BIN`, when set, is the only place looked at; a value that is not a file is an error.
- The stop word of an answered turn is the seam's `complete`. The refine loop also accepts `end_turn`
  and `stop` from scripted calls.
- A failed call's reason reaches the terminal twice, from `lesscode-model` and from the core.
- Separation checks (task 7.4) are three steps of `tools/check_native.sh`: the `step_*` and `driver_*`
  test binaries run only after no `lesscode-model` was found; `native/Cargo.lock` may name none of
  `genai`, `reqwest`, `hyper`, `ureq`, `lesscode-model`; the source scan is the existing test in
  `model/tests/call.rs`. The pipeline's container mounts `model/` for it.
- Open, for the owner: the refine loop's schedule still steps an effort and records effort and display
  in its attempt notes, although neither is sent (`regenerate refine` is not implemented).

**Amendment 11, 2026-11-16 (as built, group 8, with owner decisions of the same day;
[R113](../../../docs/research/2026-11-16/02-model-seam-release-and-final-validation.md)).**

- Pipeline: the seam's own steps (`model-fmt`, `model-clippy`, `model-test`, `model-doctest`,
  `model-budgets`, `separation-model-source`) run in the Linux job only, where the Dagger container sets
  `LESSCODE_CHECK_SEAM=1`. `separation-suites` asserts that no `lesscode-model` is present before the
  core's suite and runs no test itself. The seam and the guide optimiser share one target directory.
  The owner decided this after a run in which the client library was compiled four times per platform.
  By a second decision of the day the guide optimiser's steps run in that job as well, so no other
  platform compiles the client library; the container mounts the one guide file the dry run reads.
  A test that runs longer than five minutes is ended and named (`.config/nextest.toml` of both crates).
- Release: one more archive per target, `lesscode-model-<target>`, with the seam's own `LICENSES.md` and
  `THIRD_PARTY_NOTICES.txt`. `scripts/license-inventory.ps1` writes both files for either crate from
  locked Cargo metadata. The tag follows the core's version; the seam states its own.
- `lesscode-model --version` exists, because the release workflow runs each binary once that way.
- The install scripts take the second binary when `LESSCODE_WITH_MODEL=1`; it is not installed by
  default, since only `regenerate run` starts it.

**Amendment 12, 2026-11-17 (owner decisions by menu; four points that Amendments 2 and 10 and
[R111](../../../docs/research/2026-11-14/04-model-seam-guide-tool-on-the-seam.md) had left open).**

- `regenerate run` no longer accepts `--effort` and `--thinking-display`; it refuses them as unknown
  arguments. The refine loop's schedule no longer steps an effort, and an attempt's preregistered
  parameters name the output limit, the temperature and a directive only. This replaces the fourth and
  the last point of Amendment 10. `request_kwargs` keeps its effort and display arguments: it describes
  earlier receipts.
- A failed call's reason reaches the terminal once. The launcher's failure carries the kind of a
  failure the executable answered with (`seam::Failure`); `regenerate run` then says the label and the
  kind, and the receipt's note keeps the whole reason. Where the executable said nothing (not found,
  not started, an answer that cannot be read) the core says the reason. This replaces the seventh
  point of Amendment 10.
- Repair loop: a rejected reply that is empty or did not stop as complete is followed by the request
  last sent, not by the request as the caller stated it. Before any repair the two are the same; after
  a repair the request sent again is that repair, with its reasons. Requirement 6.2 ("send the request
  again as it was") holds in both readings.
- Repair loop: a reply the model refused to give ends the loop as rejected, whatever repairs are left.
  The check is still handed the reply first. This applies to every caller of the loop: `check`,
  `measure` and the guide tool. The client library reports a content filter as a refusal, so such a
  reply also ends the loop.

**Amendment 13, 2026-12-04 (requirements Amendments 3 and 4; approved by the owner on 2026-12-04, about 21:10).** The endpoint guard of Requirement 11
is designed in two sections at the end of this file: the owner's seven design decisions, and the design
that follows from them. It adds the component Guard, a reference file in the project, the commands
`guard adopt` and `guard check`, and the reported model name in `Reply` and the record. Its tasks are group 9 of the
implementation plan.

## Overview

The model seam is a second binary, `lesscode-model`, with its library. It is the only place in the
repository that talks to a model service. It is built on an existing client library, adds what that
library does not do (waiting with an estimate, the check command, the repair loop, the record of calls),
and is reached by the core through a process boundary: one request in, one reply out. The core keeps its
commands, its receipts and the fence, and loses its HTTP code.

### Goals

- One endpoint file works for a vendor's service, another vendor's and a local one, with the same call.
- A wait is announced with an estimate; a failure states its reason on the terminal.
- An adopter can check a configured endpoint in one command.
- The core and the driver link no client library and make no model call themselves.

### Non-Goals

- No change to what admission, the control cases or the step flow decide.
- No streaming to the user, no tool calls by the model, no prices, no ranking of models.
- No decision about what a model is asked to do with a codebase.
- No plugin system for client libraries: one library, replaceable only by changing the seam.

## Boundary Commitments

### This Spec Owns

- The crate `model/` (`lesscode-model`): the call, waiting, notices, the record, the repair loop, the check
  command, the process protocol.
- The way the core's `regenerate` command and the research tool reach a model.
- The content of new receipts where it concerns what was sent to a model.
- Building and releasing the second binary.

### Out of Boundary

- `native/src/step/` and `native/src/adapters/driver/`: untouched.
- The checks themselves: `parse_result`, `prepare_candidate`, `evaluate_tier1_static`, admission, controls.
  The seam calls them or is handed them; it does not change them.
- Prompts: `build_prompt` and the guides stay where they are.
- The onboarding skill and the later spec on proposing simplifications.

### Allowed Dependencies

- `model/` may depend on: the chosen client library, an async runtime used only inside the crate,
  `serde`/`serde_json`, `clap`, and `lesscode-core` as a library for `load_endpoint`, `Endpoint` and the
  checks the check command runs.
- `native/` (the core) may depend on nothing new. It may start the executable `lesscode-model`. It must not
  link `model/` or any client library. After migration it no longer depends on `ureq`.
- `tools/guide-optimizer` may link `model/`.
- Direction: `model/` to `native/`, never the reverse, except by starting the executable.

### Revalidation Triggers

- A new major version of the client library, or a change of library: rerun the first cases (2.7) and the
  wait cases (3.x).
- A change to the process protocol: rerun the core's `regenerate` tests and the receipts' verification.
- A change to `Endpoint` or the endpoint file's keys: rerun requirement 1 and the check command.
- A change to what a receipt states about a call: rerun the replay test and admission of stored receipts.

## Architecture

### Existing Architecture Analysis

`native/src/regenerator.rs` holds endpoint loading, a hand-written request on `ureq`, response parsing,
receipts and the Refine/BestOfN controller. The controller already receives the model call as a function
(`ModelCall`), with `default_call_fn` as the live one. `tools/guide-optimizer/src/model.rs` has a second
client. The step flow and the driver have no network code. Details and sources: research.md.

### Architecture Pattern & Boundary Map

```mermaid
flowchart LR
    subgraph core["lesscode-core (native/)"]
        step["step flow, driver<br/>no model call"]
        regen["regenerate: prompts,<br/>controller, receipts"]
        fence["fence: parse, prepare,<br/>static checks, admission"]
        launcher["seam launcher<br/>(starts the executable)"]
    end
    subgraph seam["lesscode-model (model/)"]
        proto["call / check commands<br/>process protocol"]
        callc["call + waiting + notices"]
        repair["repair loop"]
        record["record of calls"]
        lib["client library"]
    end
    tool["tools/guide-optimizer"]
    ep[("endpoint: vendor service<br/>or localhost")]
    file[/"endpoint file"/]

    regen --> launcher -- "one request, one reply" --> proto --> callc --> lib --> ep
    regen --> fence
    tool -- links --> repair --> callc
    proto --> repair
    callc --> record
    file --> callc
    seam -. "uses as library: load_endpoint, checks" .-> core
```

Pattern: a process boundary between a model-free core and one adapter crate. The seam is an adapter with
one port (the call); the library behind it is an implementation detail.

### Technology Stack

| Concern | Choice | Status |
| --- | --- | --- |
| Client library | `genai` 0.7.4 (MIT or Apache-2.0), pinned | chosen; gate P1 passed, the alternative `llm` 1.3.8 failed (R105) |
| TLS | the library's default (`rustls`); the platform's TLS (`native-tls`) builds as well | gate P2 (R106) |
| Async runtime | `tokio`, current-thread, created inside the seam's blocking functions; no async in any public signature | follows from the library |
| Process protocol | JSON on standard input and output, notices on standard error | this design |
| Language, lints, tests | Rust 1.98.1, `clippy`, `cargo-nextest`, as the core | project standard |
| Lock file | the seam's own `Cargo.lock`; not a workspace member, like `tools/guide-optimizer` | project pattern |

## File Structure Plan

### Directory Structure

```
model/
  Cargo.toml            crate lesscode-model: library and binary
  Cargo.lock
  src/
    lib.rs              public surface: re-exports, nothing else
    request.rs          CallRequest, Reply, Stop, Sent: the data of one call
    client.rs           one call through the client library; maps style to adapter, reads the reply
    wait.rs             WaitPolicy, recognising a refusal to wait out, estimating, the wait loop
    notice.rs           Notice trait and the terminal notice (standard error)
    error.rs            CallError and its one-line reasons; shortens an endpoint's message; no key
    record.rs           one JSON line per call to the path the caller names
    repair.rs           the repair loop around a caller's check
    check.rs            the fixed task of the check command and its judgement by the core's checks
    protocol.rs         JSON forms of the call and check commands; exit codes
    measure.rs          trials over a task set, the indicator, the verdict rule
    taskset.rs          a task set and its check; the built-in set and its files
    main.rs             command line: call, check, measure
  tasks/                the built-in task set: four small modules with their requests
  tests/
    stub_endpoint.rs    a local stub service for refusals, stated waits, parts, cut-off, silence
    call.rs             requirement 2 against the stub
    waiting.rs          requirement 3 against the stub
    failures.rs         requirement 4 and the key never shown
    repair.rs           requirement 6 with scripted replies
    check_command.rs    requirement 5 through the binary
    measure.rs          requirement 10 with scripted replies and through the binary
    live.rs             the first cases, run only when an endpoint file is named in the environment
```

### Modified Files

| File | Change |
| --- | --- |
| `native/src/regenerator.rs` | remove `ureq_post`, `openai_call` and the hand-written `call`; `default_call_fn` and `cmd_run` reach the model through the launcher; a failed turn writes its reason to standard error; new receipts state what was sent |
| `native/src/seam.rs` (new) | the launcher: find the executable, write the request, read the reply, pass notices through |
| `native/Cargo.toml` | drop `ureq` |
| `native/complexity-budgets.json` | ceiling for `seam.rs`; `regenerator.rs` shrinks |
| `native/tests/regenerator.rs` | transport tests move to the launcher with a scripted executable; the replay test stays |
| `tools/guide-optimizer/src/model.rs` | `Live` calls the seam; its own request, reply reading and wait are deleted |
| `tools/guide-optimizer/src/adapter.rs` | its repair turns use `repair.rs` |
| `tools/guide-optimizer/Cargo.toml` | depend on `model/` |
| `.github/workflows/release.yml` | build and publish `lesscode-model` for the five targets |
| `.github/workflows/native-core.yml`, `.dagger/` | build and test `model/` |
| `.env.sample`, `README.md`, `docs/` | the endpoint file, the check command, installing the second binary |

## System Flows

### One call

```mermaid
sequenceDiagram
    participant C as caller
    participant S as seam: call
    participant W as wait
    participant L as client library
    participant E as endpoint
    C->>S: CallRequest, endpoint file
    S->>L: request with stated settings only
    L->>E: request
    alt refused: rate limit
        E-->>L: refusal (status, message, stated wait?)
        L-->>W: refusal
        W->>C: notice: waiting for HOST, about N s
        W->>L: send again after N s
    else answered
        E-->>L: reply (text or parts)
    end
    L-->>S: text, stop reason, tokens
    S->>S: record the call
    S-->>C: Reply
```

A refusal that is not a rate limit, or a wait beyond the limit, ends the call with a `CallError`; the
reason is written to standard error and returned.

### Repair loop

1. Call with the request. 2. Hand the reply's text to the caller's check. 3. Passed: return it as
accepted. 4. Rejected with a reply: call afresh with the request, the rejected reply and the reasons.
5. No reply or cut off: call again with the request as it was. 6. After the allowed repairs: return the
last reply marked rejected, with every attempt.

### The core's `regenerate` through the launcher

`regenerate run` builds the prompts as today, hands them to the launcher, the launcher starts
`lesscode-model call`, the executable's notices appear on the user's terminal, and the reply's text goes
to `parse_result` and the existing checks. The receipt is written by the core as today.

## Requirements Traceability

| Requirement | Met by |
| --- | --- |
| 1.1, 1.2, 1.3, 1.4, 1.5 | `load_endpoint` in the core, unchanged in its keys; `client.rs` reads the `Endpoint`; unknown style and missing entries are refused before any call |
| 1.6 | `client.rs` treats the address as data; a local stub and the owner's local endpoint are test cases |
| 1.7 | `error.rs` builds every message from fields that exclude the key; `record.rs` has no key field; test `failures.rs` searches all output for the key |
| 1.8 | `client.rs` has no address, model or key constant; test: source scan for the first cases' names and for URLs |
| 2.1, 2.2 | `request.rs` (`CallRequest` with optional settings), `client.rs` sends only `Some` values and reports them as `Sent` |
| 2.3, 2.4, 2.5 | `client.rs` reads text parts, leaves out reasoning, maps the stop reason to `Stop`, reads tokens |
| 2.6 | `client.rs`: `structure` asks the endpoint for that structure where it can; `Reply.structured` says whether the text parses to it |
| 2.7 | `tests/live.rs`, run in gate P1 and recorded in a research entry |
| 2.8 | no model name in `model/src`; test: source scan |
| 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.8 | `wait.rs` and `notice.rs`; one call at a time per `call`; `Reply.waits` and the record carry the waits |
| 4.1, 4.2, 4.3, 4.5 | `error.rs` (`CallError` variants and their reasons), written by `notice.rs`; `repair.rs` reports a rejected answer as `Rejected`, never as `CallError` |
| 4.4 | `protocol.rs` exit codes; the core's launcher and `regenerate` return non-zero |
| 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7 | `check.rs` and `main.rs check`; the task's files are embedded and written to a temporary directory |
| 6.1, 6.2, 6.3, 6.4, 6.5, 6.6, 6.7 | `repair.rs` |
| 7.1, 7.2 | no change under `native/src/step/` and `native/src/adapters/driver/`; test: the step flow's suite passes with no `lesscode-model` on the machine |
| 7.3, 7.4, 7.5 | `repair.rs` takes the check as a required argument and writes no file; `check.rs` calls the core's checks unchanged |
| 8.1, 8.5 | `native/src/seam.rs`, `default_call_fn`, `cmd_run` |
| 8.2 | `tools/guide-optimizer/src/model.rs` |
| 8.3, 8.4 | the launcher returns `Sent`; the receipt's call fact is built from it |
| 8.6 | the functions that verify earlier receipts (`request_kwargs`, `hash_set`) stay; the replay test stays |
| 9.1, 9.2, 9.3, 9.4 | `record.rs` |
| 10.1, 10.2, 10.3, 10.7, 10.9, 10.12, 10.13 | `measure.rs`: trials through `repair.rs`, counts, cost per accepted answer, trials not run |
| 10.4, 10.5, 10.6, 10.8 | `measure.rs`: the verdict rule, one function over the counts |
| 10.10, 10.11 | `taskset.rs`: the built-in set and the form a caller supplies |
| 10.14, 10.15 | `main.rs measure`: exit codes; trials run in a temporary directory |

## Components and Interfaces

| Component | Domain/Layer | Intent | Req Coverage | Files |
| --- | --- | --- | --- | --- |
| CallData | seam | The data of one call: request, reply, what was sent | 2.1, 2.2, 2.4, 2.5 | model/src/request.rs, model/src/lib.rs |
| Call | seam | One call through the client library, read in any shape | 1.1, 1.2, 1.3, 1.6, 1.8, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.8 | model/src/client.rs |
| Waiting | seam | Wait out a refusal, estimate, tell the user, stop at the limits | 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.8 | model/src/wait.rs, model/src/notice.rs |
| Failures | seam | Reasons of a failed call, without the key | 1.4, 1.5, 1.7, 4.1, 4.2, 4.3, 4.5 | model/src/error.rs, model/src/notice.rs |
| Record | seam | One line per call where the caller says | 9.1, 9.2, 9.3, 9.4 | model/src/record.rs |
| RepairLoop | seam | Propose, check, repair with reasons | 6.1, 6.2, 6.3, 6.4, 6.5, 6.6, 6.7, 7.3, 7.4 | model/src/repair.rs |
| CheckCommand | seam, command line | Is this endpoint usable | 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 7.5 | model/src/check.rs, model/src/main.rs |
| ProcessProtocol | seam, command line | One request in, one reply out, exit codes | 4.4 | model/src/protocol.rs, model/src/main.rs |
| Launcher | core | Start the executable for a model request | 7.2, 8.1, 8.3, 8.4, 8.5 | native/src/seam.rs |
| Measure | seam, command line | The indicator of a model against a task set, and its verdict | 10.1, 10.2, 10.3, 10.4, 10.5, 10.6, 10.7, 10.8, 10.9, 10.10, 10.11, 10.12, 10.13, 10.14, 10.15 | model/src/measure.rs, model/src/taskset.rs, model/src/main.rs |

### Call data

File: `request.rs`.

```rust
pub struct CallRequest {
    pub purpose: String,                  // named by the caller, goes into the record
    pub system: String,
    pub user: String,
    pub max_output_tokens: u32,
    pub temperature: Option<f64>,         // sent only when Some
    pub structure: Option<serde_json::Value>, // a JSON schema the reply should satisfy
}

pub enum Stop { Complete, CutOff, Refused, Other(String) }

/// What was actually sent, for receipts and records.
pub struct Sent {
    pub host: String,
    pub model: String,
    pub max_output_tokens: u32,
    pub temperature: Option<f64>,
    pub reasoning_level: Option<String>,
    pub structure_requested: bool,
}

pub struct Wait { pub seconds: f64, pub stated_by_endpoint: bool }

pub struct Reply {
    pub text: String,                     // text parts joined, no reasoning
    pub stop: Stop,
    pub input_tokens: u64,
    pub output_tokens: u64,
    pub reasoning_tokens: Option<u64>,
    pub cached_input_tokens: Option<u64>,
    pub structured: Option<bool>,         // Some only when a structure was asked for
    pub seconds: f64,
    pub waits: Vec<Wait>,
    pub sent: Sent,
}
```

### Call

File: `client.rs`.

```rust
pub struct Limits { pub wait: WaitPolicy, pub answer_seconds: u64 }

pub fn call(
    endpoint: &lesscode_core::regenerator::Endpoint,
    request: &CallRequest,
    limits: &Limits,
    notice: &dyn Notice,
    record: Option<&std::path::Path>,
) -> Result<Reply, CallError>;
```

- Blocking. Creates a current-thread runtime for the duration of the call.
- Maps the endpoint's style to the library's adapter; the address and key go to the library as data.
- Sends `max_output_tokens`, and `temperature`, the reasoning level and the structure only when stated.
- Precondition: the endpoint is complete (`load_endpoint` succeeded). Postcondition: exactly one record
  line when `record` is given, whether the call succeeded or not.

### Waiting

Files: `wait.rs`, `notice.rs`.

```rust
pub struct WaitPolicy { pub total_seconds: u64 }      // default 600

pub trait Notice {
    fn waiting(&self, host: &str, expected_seconds: u64, waited_so_far: u64, attempt: u32);
    fn still_running(&self, host: &str, running_seconds: u64);
    fn failed(&self, reason: &str);
}
pub struct Terminal;                                   // writes to standard error
```

- A refusal is waited out when its status says "too many requests" or "service unavailable". Anything
  else is a failure.
- The estimate, in this order: a wait the endpoint states in its reply's headers; a number of seconds the
  endpoint states in its message; otherwise a first step of ten seconds. The wait actually made is the
  larger of that and twice the wait that has just failed in this call, so a stated wait that proves
  untrue is not repeated until the limit (shown on a stub in
  [R106](../../../docs/research/2026-11-12/13-model-seam-gate-p2-p3.md)).
- Before each wait: `waiting`. While an accepted call runs longer than twice the median of the earlier
  calls of this process, or longer than 60 seconds when there is none: `still_running` every 30 seconds.
- When the waits of one call exceed `total_seconds`: `CallError::WaitLimit`.
- One request at a time within a call; nothing is sent in parallel to shorten a wait.

### Failures

File: `error.rs`.

```rust
pub enum CallError {
    Config(String),                                   // endpoint file: which file, which entry
    Unreachable { host: String, detail: String },
    Refused { host: String, status: u16, said: String },   // said: the endpoint's message, at most 300 characters
    NoAnswerInTime { host: String, seconds: u64 },
    WaitLimit { host: String, waited_seconds: u64, limit_seconds: u64, attempts: u32 },
}
impl CallError { pub fn reason(&self) -> String }      // one line; never contains the key
```

### Record

File: `record.rs`.

One JSON line per call appended to the path the caller names: time, purpose, host, model, success, the
settings sent, tokens in and out, reasoning and cached tokens where reported, seconds, waits, and the
reason of a failure. No key. No file is written when no path is given.

### Repair loop

File: `repair.rs`.

```rust
pub struct Verdict { pub passed: bool, pub reasons: Vec<String> }
pub struct Attempt { pub passed: bool, pub reasons: Vec<String>, pub stop: Stop,
                     pub input_tokens: u64, pub output_tokens: u64 }
pub enum Outcome {
    Accepted { reply: Reply, attempts: Vec<Attempt> },
    Rejected { last: Option<Reply>, attempts: Vec<Attempt> },
    Failed { error: CallError, attempts: Vec<Attempt> },
}

pub fn with_repairs(
    call: &mut dyn FnMut(&CallRequest) -> Result<Reply, CallError>,
    request: &CallRequest,
    check: &mut dyn FnMut(&str) -> Verdict,
    repairs: usize,                                    // default 2
) -> Outcome;
```

The check is a required argument: there is no way to run the loop without one. `Accepted` is constructed
in one place, after a `Verdict` with `passed`.

### Check command

Files: `check.rs`, `main.rs`.

`lesscode-model check --endpoint-env FILE [--max-wait SECONDS]`

- The task: the ten-line Python function of R102 with its request, embedded in the binary and written to
  a temporary directory. The check: the core's `parse_result`, then `prepare_candidate` and
  `evaluate_tier1_static` on the candidate. At most two repairs, so at most three calls.
- Output: the model that answered, seconds, tokens, waits, and either "this endpoint can be used" or the
  refusal in the endpoint's words or the check that rejected the reply.
- Exit codes: 0 usable; 3 the endpoint failed; 4 the reply was rejected by the check; 2 usage.
- Writes nothing in the current directory.

### Measure

Files: `measure.rs`, `taskset.rs`, `main.rs`. Added 2026-11-13 with requirements Amendment 2.

The question it answers: is this model good enough for this kind of task, alone or with the repair loop,
or does more have to be built around it. "Good enough" has no meaning without a task set and its check,
so both are named in every report.

```rust
pub struct Task { pub id: String, pub request: CallRequest }
pub struct TaskSet {
    pub name: String,
    pub check_name: String,
    pub tasks: Vec<Task>,
}

pub struct Counts {
    pub trials: u32,
    pub not_run: u32,          // a call failed for a reason of the endpoint
    pub first_passed: u32,     // the first reply passed the check
    pub passed: u32,           // passed within the repairs allowed
    pub calls: u32,
    pub output_tokens: u64,
    pub seconds: f64,          // waits included
}

pub enum Verdict {
    GoodEnoughDirect,          // first_passed / run >= 3/4
    GoodEnoughWithRepair,      // else passed / run >= 9/10
    NotGoodEnoughAsIs,         // else; an optimiser around the instruction is indicated
    // quick mode only
    GoodEnoughSoFar,           // all five passed
    NotGoodEnough,             // at most two passed
    Undecided,
    NoVerdict { why: String }, // more than one fifth of the trials not run
}

pub fn verdict(counts: &Counts, quick: bool) -> Verdict;

pub fn measure(
    call: &mut dyn FnMut(&CallRequest) -> Result<Reply, CallError>,
    set: &TaskSet,
    check: &mut dyn FnMut(&Task, &str) -> crate::repair::Verdict,
    trials: u32,               // spread evenly over the tasks of the set
    repairs: usize,
) -> Counts;
```

- A trial is `with_repairs` on one task. Rates are taken over the trials that ran.
- `verdict` is a pure function of the counts; the thresholds are two constants beside it, with the runs
  they come from named in a comment.
- The built-in set: four small Python modules, each with a request in the form of a regenerate turn and a
  stated target, checked by the core's `parse_result`, `prepare_candidate` and `evaluate_tier1_static`.
  Graded: one that every model tried so far passes at once (the function of R102), one with a public
  name that must survive, one with a statement target that a careless rewrite misses, one with state
  spread over two functions. Twenty trials are five of each.
- A caller's set: the next spec supplies requests that ask for a simplification and the step flow as the
  check; `measure` is the same.
- `lesscode-model measure --endpoint-env FILE [--trials N] [--quick] [--task-set DIR] [--out FILE]`
  prints the task set, the check, the model, the counts with their rates, calls, output tokens and time
  per accepted answer, and the verdict; `--out` writes the same as JSON. Exit codes: 0 for the three
  "good enough" verdicts; 4 for "not good enough", "not good enough as is" and "undecided"; 3 for no
  verdict; 2 usage. Trials run in a temporary directory.
- What the verdict means for "a DSPy-style algorithm around the model": the repair loop is the smallest
  such algorithm and is always available. "Good enough direct" says it is rarely needed; "good enough
  with the repair loop" says it is needed and sufficient; "not good enough as is" says to try an optimiser
  around the instruction (`tools/guide-optimizer`) and to measure its result with this same command. The
  runs of 2026-11-10 to 2026-11-12 show both outcomes of that: it lifted one model and did nothing for
  another.

### Process protocol

Files: `protocol.rs`, `main.rs`.

`lesscode-model call --endpoint-env FILE [--record PATH] [--max-wait SECONDS] [--answer-limit SECONDS]`

- Standard input: one `CallRequest` as JSON. Standard output: one JSON object, `{"ok": true, "reply": …}`
  or `{"ok": false, "error": {"kind": …, "reason": …}}`. Standard error: notices and the failure reason,
  for the user.
- Exit codes: 0 answered; 3 the call failed; 2 usage or unreadable request.
- The protocol carries a `"protocol": 1` field in both directions; the launcher refuses another number.

### Launcher

File: `native/src/seam.rs`, in the core.

```rust
pub struct SeamReply { pub text: String, pub meta: J }   // meta: stop, tokens, seconds, waits, sent
pub fn call_through_seam(
    endpoint_file: Option<&Path>, system: &str, user: &str,
    max_output_tokens: i64, temperature: Option<f64>, structure: Option<&J>,
) -> Result<SeamReply, String>;
```

- Finds the executable: the path in `LESSCODE_MODEL_BIN`, else beside the running executable, else on the
  search path. Not found: an error that says the model commands need `lesscode-model` and where it was
  looked for.
- Standard error of the executable is inherited, so notices reach the terminal.
- Uses only the standard library and the core's JSON type.

## Data Models

- Endpoint file: unchanged keys (`LESSCODE_MODEL_API_STYLE`, `_BASE_URL`, `_NAME`, `_API_KEY`, optional
  `_REASONING_EFFORT`); model and level may be set per run in the environment.
- Receipt, new turns: the call fact gains `"mode": "seam-1"` and the `Sent` fields; it carries no `effort`
  or `temperature` unless sent. Receipts written before stay as they are and verify with the functions
  that exist.
- Record line: see Record.

## Error Handling

| Situation | What the user sees | Exit |
| --- | --- | --- |
| endpoint file missing or incomplete | the file and the entry | 2 |
| unknown request style | the styles known | 2 |
| endpoint not reachable | host and the transport's message | 3 |
| refused, not a rate limit | host, status, the endpoint's message shortened | 3 |
| rate limit | a notice with an estimate before each wait; after the limit, waited time, limit and attempts | 3 after the limit |
| no answer within the answer limit | host and the limit | 3 |
| reply cut off | reported as cut off; in the repair loop the request is sent again | none by itself |
| reply rejected by the check | the check's reasons; marked rejected | 4 from the check command |
| `lesscode-model` not installed | which command needs it and where it was looked for | 3 from `regenerate` |

Monitoring is the record of calls; nothing is sent anywhere else.

## Testing Strategy

- **Call against a stub endpoint** (`tests/call.rs`): reply as a string and as parts with reasoning
  (2.3); stop reasons and tokens (2.4); cut-off (2.5); a structure asked for and met, and not met (2.6);
  a request without temperature carries none on the wire, with one carries it (2.2).
- **Waiting** (`tests/waiting.rs`): refusal with a stated wait in a header, in the message, and with
  neither; the notice names host and estimate before the wait (3.2 to 3.4); a slow answer produces
  `still_running` (3.5); the limit ends the call with the report (3.6); waits appear in the reply and the
  record (3.7); the stub sees never more than one open request (3.8). Time is injected, the tests do not
  sleep.
- **Failures** (`tests/failures.rs`): unreachable, refused, silent (4.1 to 4.3); the key appears in no
  output, record or error (1.7, 9.3); missing file and entry (1.4), unknown style (1.5).
- **Repair** (`tests/repair.rs`): accepted on the first, second and third call; rejected after two
  repairs with all reasons (6.5); a cut-off reply is asked again unchanged (6.2); `Accepted` never without
  a passed verdict (6.7); the loop does not compile without a check (7.4).
- **Check command** (`tests/check_command.rs`): through the binary against the stub: usable, refused,
  rejected; exit codes; at most three requests seen by the stub (5.6); no file in the working directory
  (5.7).
- **Measure** (`tests/measure.rs`): the verdict rule at and around each threshold (15 and 14 of 20 first
  replies; 18 and 17 of 20 passed; the three quick outcomes; five of twenty not run gives no verdict)
  (10.4 to 10.6, 10.8, 10.13); with scripted replies, counts and cost per accepted answer (10.1 to 10.3),
  an endpoint failure counted as not run (10.12); through the binary against the stub: the report names
  task set, check, model and trials (10.9), exit codes (10.14), a supplied task set (10.11), no file in
  the working directory (10.15).
- **Core** (`native/tests/regenerator.rs`): `regenerate run` with a scripted executable in place of
  `lesscode-model`; the receipt states what the executable reported as sent and nothing else (8.3, 8.4);
  a failed turn's reason on standard error (8.5); the executable missing (7.2 message); the recorded
  three-turn replay still passes (8.6).
- **Separation** (CI): the step flow's and driver's suites run on a machine image without
  `lesscode-model` (7.1, 7.2); a scan of `native/Cargo.lock` finds no client library; a scan of
  `model/src` finds no model name and no address (1.8, 2.8).
- **Live first cases** (`tests/live.rs`): the six cases of 2.7 and the check command on each, run by hand
  with endpoint files outside the repository and recorded in a research entry; not part of CI.

## Security Considerations

- The key is read by `load_endpoint`, handed to the client library and held nowhere else. It is not a
  field of any type that is printed, recorded or serialised.
- The process protocol passes the endpoint file's path, not the key.
- An endpoint's message is shortened to 300 characters before it is shown or recorded.
- New dependencies are pinned in the seam's own lock file; the core's lock file does not change except
  for the removal of `ureq`.

## Performance & Scalability

One process start per call from the core: tens of milliseconds against calls of seconds to minutes. No
shared state between calls; the median for `still_running` lives for one process only.

## Migration Strategy

1. Build `model/` with its tests against the stub; nothing else changes.
2. Run the first cases and the check command live.
3. Move `tools/guide-optimizer` onto the seam; delete its client.
4. Add the launcher to the core; move `regenerate` onto it; remove the hand-written request and `ureq`.
5. Release both binaries; update the docs.

Each step leaves the repository working. Step 4 is the only one that changes the core.

## Prototype gate

See [prototype-gate.md](prototype-gate.md). Assessed 2026-11-12 as `proceed`: P1 passed (one library on
all six first cases), P2 passed (five targets, either TLS option), P3 passed on a stub, P4 passed for the
process boundary and earlier receipts. Two items are carried into implementation, each as a task with
its check: one real refusal waited out with its announced estimate (3.1 to 3.4 live), and a new receipt
that states only what was sent (8.4), shown once the hand-written request has left the core.

Found in the gate and taken into this design: the seam returns a reply's text as the model wrote it, and
the core removes one code fence around it before parsing; the Anthropic style's address gets its version
segment when the endpoint file leaves it out.

## Contradictions and disposition

Compared: requirements and brief of this spec, steering (`tech.md`, `structure.md`, `prototype-first.md`,
roadmap), `native/src/regenerator.rs`, the specs `deconvolution-loop` and `refinement-evidence-integrity`
(receipts), `README.md`, the research entries R36 (dependency decision for `ureq`), R99, R102, R103.

| # | Competing claims | Authority | Resolution | Verification | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Requirement 3.6 limits "the total wait for one call" to ten minutes; the term "wait" in the requirements includes the time an endpoint takes to answer. Mistral Large needed three to six minutes per call on 2026-11-12, and long answers can exceed ten | owner, 2026-11-12 | the ten minutes count time spent on refused attempts and pauses; the time an accepted call takes to answer has its own limit (60 minutes, as today) and produces "still running" notices | tests in `waiting.rs` for both limits | resolved: owner agreed 2026-11-12 (requirements Amendment 1) |
| 2 | The core has model HTTP code on `ureq` by the dependency decision of R36; requirement 7 and the brief want the core free of it | owner, 2026-11-12 (later) | the hand-written request and `ureq` leave the core in migration step 4 | scan of `native/Cargo.lock` | resolved by design |
| 3 | Receipts hash a request shape that includes `effort` and `temperature` (`request_kwargs`); requirement 8.4 forbids stating a setting that was not sent | requirement 8.4, with 8.6 for earlier receipts | new receipts carry `"mode": "seam-1"` and the settings sent; earlier receipts keep their form and their verification | replay test; admission of stored receipts | resolved by design; shown in gate P4 |
| 4 | `tech.md` and R36 favour few pinned dependencies; the client library adds about 180 crates | owner instruction to use an existing library | the library lives only in `model/` with its own lock file | gate P2; scan of the core's lock file | open empirical risk (P2) |
| 5 | Requirement 2.7 names a model on Anthropic's service as a first case; the only Anthropic endpoint file is the owner's, under a spend stop of 40 USD with about 32.9 recorded | owner | at most three small calls for this case, inside the stop | the record of calls | resolved: owner agreed 2026-11-12 (requirements Amendment 1) |
| 6 | `README.md` lists `regenerate` among the core's commands; after migration it needs a second binary | this design | the command stays in the core and says what is missing when the seam is not installed; docs updated | test for the message | resolved by design |
| 7 | The check command's "same fence" (5.2): `regenerate`'s runtime checks need a project's tests, which a check on an adopter's machine does not have | requirement 5.7 (changes no file of the project) | the check uses the parsing and static checks only, on an embedded task | `check_command.rs` | resolved by design; stated in the docs as "the model can produce an answer the tool accepts in form", not "the model's changes are correct" |

## The endpoint guard (Requirement 11): the owner's design decisions, 2026-12-04

Taken by menu on 2026-12-04, after the gates on the stand-in
([R213](../../../docs/research/2026-12-03/01-endpoint-guard-gate.md)) and on GLM 5.3
([R214](../../../docs/research/2026-12-04/01-endpoint-guard-real-spread.md)). The design sections for
Requirement 11 follow from these decisions. They still need the owner's approval before any tasks are written.

1. **Time:** the median seconds per call takes the place of seconds per accepted answer. Calls per accepted
   answer stays.
2. **Floor:** the tolerances for the share of trials not run and the share of answered calls cut off are at
   least two trials' worth at each size (2 of 40 = 0.05 for the pooled decision).
3. **Scope:** the guard is a library in the seam, with the commands `lesscode-model guard adopt` and
   `guard check`, tested on the built-in task set. Integration points plug in later. 11.2 (the reported
   name in `Reply` and in every record line) is part of this design. The optimiser (11.8) is deferred until
   an integration point has one.
4. **Spread at adoption:** the full spread, as gated: 10 measurements of 20 trials, 20 of 5 and 10 of 40,
   about 800 calls on GLM 5.3.
5. **Task-set change:** the reference stores a fingerprint (hash) of the task set, check, model and endpoint
   settings. On a mismatch the verdict is "no valid reference", the run goes on with its results marked not
   valid, and the command ends with the guard's exit code until `guard adopt` runs again.
6. **Where the reference lives:** one JSON file per integration point in the project, committed with the
   code. It holds the reference, the tolerances and the measurements they came from (11.3). The call
   records stay under `D:\BuildArtifacts`.
7. **Exit code:** 5, for "endpoint lowered the process" and for "no valid reference" alike.

Decisions 1 and 2 change revision 1 as it was gated: the gates measured seconds per accepted answer and
used no floor. Before tasks, both are checked again on the gates' recorded runs (stand-in runs 2 and 3,
GLM run 4), with no new calls. The check passes if G1 to G7 and R3 still hold.

*Corrected the same day:* the record holds a call's seconds rounded to a tenth, too coarse for the
stand-in's 40 ms. The stand-in was therefore run again (free, local) and only GLM's run 4 was computed
again from its records. Preregistered as revision 2 in the [gate](endpoint-guard-gate.md).

## The endpoint guard (Requirement 11): design

Written 2026-12-04 from the approved Requirement 11 (requirements Amendment 3) and the seven decisions
above. **Approved by the owner on 2026-12-04, about 21:10** ("approved"), with criterion 11.1 reworded in requirements Amendment 4. Until then no task was written and no production code changed for this
section. Evidence: the gate's revision 1 on the stand-in (R213) and on GLM 5.3 (R214), and its revisions
2 and 3 ([R215](../../../docs/research/2026-12-04/02-endpoint-guard-design-revisions.md)).

**What the gate changed in this design.** Decisions 1 and 2 were tested as revision 2. It failed one
expectation: on the plain stand-in the weaker model was reported in 17 of 20 runs (19 needed). The cause
was the reference, one measurement of 20 trials that had come out low, and not the time measure or the
floor. Revision 3 pools the reference with the spread's ten measurements of 20 trials and passed every
expectation. This design is revision 3.

**Settled with the approval:** criterion 11.1 said the reference is "one full measurement". Here it is
eleven of them counted as one (220 trials), at no extra call. The owner approved the design as written,
and 11.1 is reworded in requirements Amendment 4.

### What it adds, in one paragraph

Every call records the model name the endpoint reported. A new component, Guard, compares measurements
with a reference kept in the project. `guard adopt` measures the reference and the spread of an unchanged
endpoint and writes them, with the tolerances that follow, to one file. `guard check`, and any integration
point through the library, makes a short check before and after a run, counts the run's own calls, makes a
full measurement only when something moved, and reports one of three verdicts. Nothing else in the seam
changes its behaviour.

### Boundary

- **Owned here:** the reported name in `Reply` and the record; the reference file and its fingerprint; the
  six measures, the tolerance rule and the decision; the two commands; the guard's verdict as data for
  reports (11.12).
- **Not owned here:** an integration point's task set and check (its own spec supplies them, as for
  `measure`); showing the verdict on a page (`report-set`, Requirement 13, reads it); an optimiser (11.8,
  deferred by decision 3).
- **The core stays free of models** (Requirement 7): all of this lives in `model/`.
- **Revalidation triggers:** a change of the tolerance rule, of a measure, or of the sizes 5, 20 and 40
  needs the gate again. A change of the record's fields needs the guard's reading of old records checked.

### Files

```
model/src/
  request.rs     Reply gains `reported_model`
  client.rs      reads the name the client library holds for the response
  record.rs      writes `reported_model`; seconds to the millisecond
  guard.rs       (new) Observed, the six measures, tolerances, what moved, the verdict; no call, no file
  reference.rs   (new) the reference file: its form, reading, writing, the fingerprint
  guard_run.rs   (new) adopt and the guarded run: the order of measurements around a run
  main.rs        commands `guard adopt` and `guard check`
model/tests/
  guard.rs            the decision on scripted endpoints, through the library
  guard_command.rs    the two commands through the binary, exit codes
  stub_endpoint       gains: a reported name, a share of refusals, a hold, an output limit
```

`docs/model-endpoint.md` gains a section on the guard. `.dagger/` and the workflow already build and test
`model/`; the new tests use the stub only and make no paid call.

### Call data and record (11.2)

```rust
pub struct Reply {
    // ... as today ...
    pub reported_model: Option<String>,   // the name the endpoint put in its response; None when it gave none
}
```

- `client.rs` takes it from the response of the client library (`provider_model_iden` in genai 0.7.4). The
  gate read it this way on the stand-in and on GLM 5.3.
- The record line gains `"reported_model"` when the endpoint gave one. `"model"` stays the name that was
  sent. A line without the field reads as "not reported". Receipts are built from `Sent` and do not
  change, so earlier receipts verify as before (8.6).
- The record writes `seconds` with three decimals in place of one. The guard takes the time of the run's
  calls from the record (11.5), and a tenth of a second cannot tell a 40 ms answer from a 90 ms one.
- The process protocol's reply carries the new field. It is an added optional field; the protocol number
  stays 1.

### The measures and the decision (11.3, 11.5 to 11.7, 11.9, 11.10)

File `guard.rs`. Pure: it reads counts and returns values, tolerances and a verdict.

```rust
pub struct Observed {
    pub trials: u32,
    pub not_run: u32,            // the endpoint failed the trial
    pub first_passed: u32,
    pub passed: u32,             // within the repairs allowed
    pub calls: u32,
    pub answered: u32,
    pub cut_off: u32,
    pub call_seconds: Vec<f64>,  // of each answered call, waits included
    pub reported: Vec<String>,   // the distinct names reported; empty when none was
}
impl Observed {
    pub fn from_record(counts: &TrialCounts, record: &Path) -> io::Result<Observed>;
    pub fn plus(&self, other: &Observed) -> Observed;      // two measurements counted as one
}

pub enum Measure { FirstReply, PassedWithinRepairs, NotRun, CutOff, CallsPerAccepted, MedianCallSeconds }

pub struct Tolerances { pub trials: u32, pub of: [f64; 6], pub from: usize }
pub fn tolerances(reference: &Observed, spread: &[Observed], trials: u32) -> Tolerances;

pub struct Moved { pub measure: String, pub now: String, pub reference: String,
                   pub tolerance: Option<f64>, pub limit: Option<f64> }
pub fn moved(reference: &Observed, now: &Observed, tolerance: &Tolerances) -> Vec<Moved>;

pub enum GuardVerdict {
    AsAtReference,                    // "endpoint as at the reference"
    Lowered,                          // "endpoint lowered the process"
    NoValidReference { why: String }, // "no valid reference"
}
```

| Measure | Value | Worse is | Tolerance |
| --- | --- | --- | --- |
| first-reply share | first replies passed / trials run | lower | absolute |
| share passed within repairs | passed / trials run | lower | absolute |
| share of trials not run | not run / trials | higher | absolute, at least two trials' worth |
| share of answered calls cut off | cut off / answered calls | higher | absolute, at least two trials' worth |
| calls per accepted answer | calls / passed | higher | relative |
| median seconds per answered call | the median over the answered calls | higher | relative |

- **The reference** is the adoption's first measurement of 20 trials and its ten spread measurements of
  20 trials, counted as one (220 trials). A single measurement of 20 can lie far from the endpoint's
  usual values, and every tolerance is measured from it.
- **Tolerance rule** (as gated, with decisions 1 and 2): for each measure and size, the largest distance
  of an unchanged measurement from the reference, plus one trial's worth (1 / trials) for a share or a
  tenth for a relative measure. The two failure shares are then raised to 2 / trials where they lie below
  it. Tolerances are one-sided: an endpoint that got better is not a breach.
- **No accepted answer** makes calls per accepted answer infinitely high; **no answered call** makes the
  median infinitely high. Both are then outside their tolerance.
- **The reported name** is not a measure with a tolerance. A name in `reported` that the reference does
  not hold is a breach at once (11.6). A reference that holds no name is matched only by no name.
- **Sizes.** Tolerances exist for 5, 20 and 40 trials. A measurement of another size uses the tolerances
  of the largest of those sizes that is not above its own: a run of 33 trials is held against the
  tolerances for 20. That is the wider tolerance, so it errs towards fewer false breaches. Counts of fewer
  than five trials are reported and not compared. The gate exercised only 5, 20 and 40.
- `moved` returns each measure outside its tolerance with its value, reference, tolerance and limit
  (11.9). In the gate every breach named what moved (120 of 120, 99 of 99).

### The reference file (11.1, 11.3; decisions 5 and 6)

File `reference.rs`. One JSON file per integration point, by default `.lesscode/endpoint/<point>.json` in
the project (`.lesscode/` already holds the signer list), committed with the code.

```json
{
  "schema": "lesscode-endpoint-reference-1",
  "point": "built-in",
  "adopted_utc": "2026-12-04T17:01:47Z",
  "tool": "lesscode-model 0.x.y",
  "fingerprint": {
    "hash": "sha256:...",
    "task_set": "built-in", "check": "core", "tasks": 4, "repairs": 2,
    "model_sent": "zai-glm-5-3", "request_style": "openai", "reasoning_level": "high"
  },
  "reference": { "trials": 220, "not_run": 0, "first_passed": 212, "passed": 220, "calls": 230,
                 "answered": 230, "cut_off": 0, "median_call_seconds": 2.1, "reported": ["zai-glm-5-3"] },
  "spread": { "5": [ ... 20 measurements ... ], "20": [ ... 11, the first one included ... ], "40": [ ... 10 ... ] },
  "tolerances": { "5": { "of": [0.36, 0.2, 0.4, 0.4, 0.44, 0.67], "from": 20 }, "20": { }, "40": { } },
  "rule": "largest distance from the reference in the spread, plus 1/trials (shares) or 0.1 (relative); failure shares at least 2/trials; towards worse only"
}
```

- **Fingerprint:** SHA-256 over the task set (each task's id and request, in order), the check's name, the
  number of repairs, the model name sent, the request style, the reasoning level and the endpoint's host.
  The host goes into the hash and is not written in clear, since the file is committed. The key is never
  read for it.
- The spread's measurements are kept in the file, so every tolerance can be recomputed from it (11.3).
  `reference.rs` recomputes them on reading and refuses a file whose stated tolerances differ.
- **Mismatch or no file:** the verdict is "no valid reference" with the part that differs (for example
  "the task set changed"). The run goes on; its results are marked as for a breach (11.11).
- The raw records of the adoption are not committed. `guard adopt` writes them where `--records` says.
- A person with another endpoint or model gets "no valid reference" from a committed file. That is
  intended: the reference says what this project's results were adopted on.

### The order of a guarded run (11.4 to 11.8, 11.13)

File `guard_run.rs`.

```rust
pub struct Point<'a> {                   // what an integration point supplies; the same form `measure` takes
    pub name: &'a str,
    pub set: &'a TaskSet,
    pub check: &'a mut dyn FnMut(&Task, &str) -> crate::repair::Verdict,
    pub repairs: usize,
}

pub fn adopt(call: &mut Caller, point: &mut Point, records: &Path, max_calls: u32) -> Result<Reference, AdoptError>;

pub struct Guard { /* the reference or why there is none, and the short check before */ }
pub fn begin(reference: &Path, endpoint: &Endpoint, call: &mut Caller, point: &mut Point) -> Guard;
impl Guard {
    /// `run`: the counts of the run's own trials and the record of its calls; None when the run made none.
    pub fn end(self, call: &mut Caller, point: &mut Point, run: Option<(&TrialCounts, &Path)>) -> GuardReport;
}

pub struct GuardReport {
    pub verdict: GuardVerdict,
    pub moved: Vec<Moved>,
    pub before: Option<Observed>, pub run: Option<Observed>, pub after: Option<Observed>,
    pub full: Option<Observed>,
    pub marks_results: bool,             // true for Lowered and NoValidReference
}
impl GuardReport { pub fn lines(&self) -> Vec<String>; pub fn json(&self) -> Value; pub fn exit(&self) -> u8; }
```

```mermaid
flowchart TD
    A[begin: read the reference, compare the fingerprint] -->|differs or missing| N[no valid reference]
    A --> B[short check, 5 trials]
    B --> R[the run's own work, counted from its record]
    R --> C[short check, 5 trials]
    C --> D{a reported name not in the reference?}
    D -->|yes| L[endpoint lowered the process]
    D -->|no| E{before, after or the run's counts outside a tolerance?}
    E -->|no| OK[endpoint as at the reference]
    E -->|yes| F[full measurement, 20 trials]
    F --> G{full pooled with the run's counts outside a tolerance?}
    G -->|no| OK
    G -->|yes| L
```

- **`adopt`:** 11 measurements of 20 trials (together the reference), 20 of 5 and 10 of 40, one call at a
  time (calls side by side would change the waits and failures being measured). It stops at `max_calls`
  (default 1,000). It writes no reference when any measurement had more than a fifth of its trials not
  run, or when more than one name was reported; it says which. On GLM 5.3 the built-in set took 796 calls
  and 34 minutes.
- **The run's own work** must be in the form of trials: each piece of work is one `with_repairs` on a task
  of the point's set, judged by its check. The integration point counts them in `TrialCounts`
  (`trials`, `not_run`, `first_passed`, `passed`; a small collector `TrialCounts::add(&Outcome)`) and
  names the record its calls went to. Calls, cut-offs, seconds and names come from that record.
- **At most one full measurement per run** (11.13: none while everything lies within tolerance). On the
  unchanged stand-in the gate started one in 20 runs, three in 20 on the noisy one.
- **11.8, deferred:** `Point` has no optimiser. The repair loop already runs inside every trial, so with
  no optimiser there is nothing to change between a full measurement and a second one, and none is made.
  The spec that brings the first optimiser adds the hook and the second measurement.
- **Not gated:** the short check after the run was not part of the gate; it is compared exactly as the one
  before. A task covers it with an endpoint that changes during the run.

### Commands

`lesscode-model guard adopt --endpoint-env FILE --point NAME [--task-set DIR] [--reference FILE] [--records DIR] [--max-calls N]`

- Prints the number of trials it will run before the first call, then one line per measurement.
- Writes the reference file and nothing else in the project. Exit codes: 0 written; 3 the endpoint could
  not be measured (no file written); 2 usage or endpoint file.

`lesscode-model guard check --endpoint-env FILE --point NAME [--task-set DIR] [--reference FILE] [--run-counts FILE --run-record FILE] [--out FILE]`

- Without `--run-counts`: one short check, and a full measurement if it moved. With them: the full order
  above for a run that has already been made, with one short check after it.
- Prints the verdict, each measure with its value, reference and tolerance, and what moved. `--out` writes
  the same as JSON; this is what a report that rests on model output includes (11.12).
- Exit codes: 0 "endpoint as at the reference"; **5** "endpoint lowered the process" and "no valid
  reference"; 2 usage or endpoint file. An endpoint that cannot be reached shows as trials not run, which
  is a breach, so it also ends with 5.
- Runs unattended and writes nothing in the project except `--out`.

### Requirements traceability (Requirement 11)

| Requirement | Met by |
| --- | --- |
| 11.1 | `guard_run.rs adopt`, `reference.rs`: the reference with its failure and cut-off shares and the reported name; pooled over eleven measurements (11.1 as reworded in Amendment 4) |
| 11.2 | `request.rs`, `client.rs`, `record.rs`: `reported_model` beside the name sent |
| 11.3 | `guard.rs tolerances` per size; the file holds the spread and the rule; decision 2's floor |
| 11.4 | `begin` and `end`: a short check of five trials before and after |
| 11.5 | `Observed::from_record` over the run's record and its `TrialCounts` |
| 11.6 | `end`: a name outside the reference is a breach with no further measurement |
| 11.7 | `end`: the full measurement, pooled with the run's counts, against the tolerances of the pooled size |
| 11.8 | deferred (decision 3): no optimiser exists; the hook comes with the first one |
| 11.9, 11.10 | `GuardVerdict` and `Moved`; `GuardReport::lines` and `json` |
| 11.11 | `GuardReport::marks_results`; the run is never stopped by the guard; exit code 5 |
| 11.12 | `GuardReport::json`, written by `--out` and returned to the integration point for its report |
| 11.13 | `end` makes a full measurement only on a moved check or count; test counts the calls |

### Error handling (added rows)

| Situation | What the user sees | Exit |
| --- | --- | --- |
| a measure outside its tolerance after the full measurement | "endpoint lowered the process", each measure that moved with value, reference and tolerance | 5 |
| a reported model name the reference does not hold | the same verdict, with both names | 5 |
| no reference file, or its fingerprint differs | "no valid reference" and what differs; how to adopt | 5 |
| a reference file that cannot be read or whose tolerances do not follow from its spread | the file and the reason | 2 |
| `guard adopt`: a measurement with more than a fifth of its trials not run, or two names | which measurement; no file written | 3 |

### Testing

- **Unit, `guard.rs`:** the pooled reference; the tolerance rule on fixed spreads, the floor at each size, one-sidedness, the
  median for odd, even and no calls, pooling, the size rule (33 trials use the tolerances for 20), a name
  outside the reference.
- **Unit, `reference.rs`:** write and read give the same reference; each part of the fingerprint changes
  the hash; a file with altered tolerances is refused; the host and the key do not appear in the file.
- **`tests/guard.rs`, on the stub:** the five changes of the gate, each scripted and not drawn, give
  "endpoint lowered the process" naming the expected measure; the unchanged stub gives "endpoint as at
  the reference" with no full measurement (the stub counts the requests, 11.13); an endpoint that changes
  during the run is caught by the check after it; one failed trial in 40 is not a breach (the floor).
- **`tests/guard_command.rs`:** `adopt` writes a file that `check` accepts; exit codes 0, 5, 3 and 2; a
  changed task set gives "no valid reference"; `check` leaves the working directory as it was.
- **`tests/record.rs`, `tests/call.rs`:** the reported name in `Reply` and the record; a record line
  without it still reads; seconds with three decimals.
- **Live, on the owner's word only:** `guard adopt` once against GLM 5.3 (about 800 calls) and
  `guard check` after it. Nothing in CI makes a paid call.

### Limits carried into the design

- The reference rests on the built-in task set until an integration point brings its own. GLM 5.3 passes
  that set almost always, so its tolerances are narrow; a harder set will widen them (R214).
- The spread is one afternoon of one endpoint. A day with rate limits may lie outside it; the floor covers
  one or two failed trials and no more.
- A slightly weaker model is not caught: 2 to 4 of 20 on the stand-in for a first-reply chance of 0.70
  against 0.85 (R213, R215).
- The pooled reference was run once on each stand-in base. How often a single measurement would have
  misled is known from one case in three runs, no more.
- No changed endpoint was measured on GLM 5.3; that its changes would be caught is read from the
  tolerances.
