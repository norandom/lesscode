# Model endpoint

Most of lesscode never calls a model. The commands that do (`regenerate run`
in the core, and the guide optimiser under `tools/`) go through a second
binary, `lesscode-model`. It reads one endpoint file, sends the request, waits
when the endpoint asks it to, and tells you what it is doing. `lesscode-core`
holds no HTTP client and no model name.

To follow this page you need an API key for an OpenAI-compatible endpoint or
for Anthropic's Messages API, or a local endpoint that speaks one of the two.
Sections 1 to 3 are enough to configure an endpoint and check it.

## Guided setup

On Windows, Lesscode 3.0 uses the built-in PowerShell for the entire installation,
including the menu. Linux and macOS use Python 3.9+ for the menu. The installer
places the setup script beside the CLI.

1. Choose the provider with **↑** or **↓** and **Enter**. You can also press
   the number shown. Skip to keep working offline.
2. Enter the provider's model ID when prompted. Custom endpoints take a base URL,
   without the chat completions or messages suffix. Use HTTPS or loopback HTTP.
3. Choose the reasoning level or leave it to the provider. The client maps
   effort to the chosen API. Some models ignore or reject particular levels.
   For Anthropic-compatible models you can also request a thinking token budget.
4. Paste the key alone at the hidden prompt. Enter it in your terminal, never
   in chat or on the command line. Check the displayed endpoint, model, effort
   and destination file before agreeing to send the test.
5. The helper sends a built-in task, with up to two repair attempts. Calls can
   incur charges. The response has to pass Lesscode's task checks. A timeout,
   malformed reply that cannot be repaired, or failed connection leaves the
   previous profile intact. A pass saves the settings and key as plain text in
   `~/.lesscode/model.env` (mode `0600` on Unix). Keep that file private.

For **Z.ai GLM-5.3**, select the first provider and press Enter to keep **max**.
The preset uses `https://api.z.ai/api/paas/v4` and sends `glm-5.3` through the
OpenAI-compatible client. GLM-5.3 keeps thinking enabled and supports low, high
or max effort. See [Z.ai Chat Completion](https://docs.z.ai/api-reference/llm/chat-completion).

On Windows, use PowerShell. Substitute your installation directory if you changed it.

```powershell
$setup = "$env:LOCALAPPDATA\Programs\lesscode-core\bin\lesscode-setup.ps1"
& $setup -Status       # Offline check
& $setup               # Configure or replace a profile
& $setup -Reasoning    # Retest a new level using your saved key
```

On Linux and macOS, use your terminal.

```sh
lesscode-setup.py --status     # Offline, no model request
lesscode-setup.py              # Configure or replace a profile
lesscode-setup.py --reasoning  # Retest a new level using your saved key
lesscode-model check           # Live response check with the current settings
```

The installer keeps a valid existing profile. Unset `LESSCODE_MODEL_ENV`,
`LESSCODE_MODEL_NAME` and `LESSCODE_MODEL_REASONING_EFFORT` before using the
wizard to write the default profile. For custom paths use the manual instructions below.
CI and noninteractive installs skip the menu. Set `LESSCODE_WITH_MODEL=1` to install
the binary without prompting, or `0` to skip installing it. A missing helper or
endpoint blocks `regenerate run`. The updated `regenerate prompt` warns early
and still prepares the prompt offline. Discovery, fault testing and step checks
do not need model access.

## 1. Install `lesscode-model`

Each platform has a separate helper archive,
`lesscode-model-<target>`. The install scripts fetch it when you set
`LESSCODE_WITH_MODEL=1`, and put it beside `lesscode-core`.

Linux and macOS:

```sh
curl -fsSL https://github.com/norandom/lesscode/releases/download/v3.0.0/install.sh | LESSCODE_VERSION=3.0.0 LESSCODE_WITH_MODEL=1 sh
```

Windows (PowerShell):

```powershell
$env:LESSCODE_VERSION = '3.0.0'
$env:LESSCODE_WITH_MODEL = '1'
Invoke-RestMethod https://github.com/norandom/lesscode/releases/download/v3.0.0/install.ps1 | Invoke-Expression
```

From a checkout, build it with Rust 1.98.1:

```sh
cargo +1.98.1 build --release --locked --manifest-path model/Cargo.toml
```

Then:

```sh
lesscode-model --version
```

`lesscode-core` looks for the binary in three places, in this order: the path
in `LESSCODE_MODEL_BIN`, the directory of `lesscode-core` itself, and the
directories of `PATH`. If `LESSCODE_MODEL_BIN` is set, only that path is tried.

## 2. Write the endpoint file

Copy [`.env.sample`](../.env.sample) to a file outside any repository, for
example `~/.lesscode/model.env`, and fill in four entries:

```ini
LESSCODE_MODEL_API_STYLE=openai
LESSCODE_MODEL_BASE_URL=https://api.mistral.ai/v1
LESSCODE_MODEL_NAME=mistral-large-4
LESSCODE_MODEL_API_KEY=replace-with-your-key
```

| Entry | Meaning |
| --- | --- |
| `LESSCODE_MODEL_API_STYLE` | `openai` for chat completions, `anthropic` for the Messages API |
| `LESSCODE_MODEL_BASE_URL` | where the endpoint is; for `openai` the address that ends in `/v1` |
| `LESSCODE_MODEL_NAME` | the model, as the endpoint names it |
| `LESSCODE_MODEL_API_KEY` | your key |
| `LESSCODE_MODEL_REASONING_EFFORT` | optional; the reasoning level, sent only when you set it |

Every command finds the file the same way: `--endpoint-env FILE` if you give
it, else the path in `LESSCODE_MODEL_ENV`, else `.lesscode/model.env` in your
home directory. `LESSCODE_MODEL_NAME` and `LESSCODE_MODEL_REASONING_EFFORT`
can also be set in the environment for one run, and then win over the file.

The key stays in that file. No command prints it or writes it to a receipt or
a record, and the core hands `lesscode-model` the path of the file, never the
key.

## 3. Check the endpoint

```sh
lesscode-model check --endpoint-env ~/.lesscode/model.env
```

The command sends one small fixed task, runs the core's own checks on the
answer, and asks again with the reasons if the answer is rejected (at most
two repairs, so at most three requests). It writes nothing into the directory
you run it in. A usable endpoint looks like this:

```text
model zai-glm-5-3 at 127.0.0.1:8765: 1 calls answered in 1.7 s, 638 tokens in, 185 tokens out, no wait
this endpoint can be used
```

| Exit code | Meaning |
| --- | --- |
| 0 | the endpoint can be used |
| 2 | the endpoint file is missing or incomplete, or the command line is wrong; nothing was sent |
| 3 | the endpoint failed: not reachable, refused the request, or did not answer in time |
| 4 | every answer was rejected by the check; the report lists the reasons per call |

If an answer needed a repair, the report also says why the earlier answers
were rejected, one line per call.

## 4. What happens while it waits

An endpoint that is busy refuses a request and asks you to come back later.
`lesscode-model` waits and sends the request again. Before each wait it says
so on standard error:

```text
[model] api.mistral.ai asks to come back later (attempt 2); waiting about 20 s, 10 s waited so far
```

The wait is what the endpoint states. If it states none, the first wait is
10 seconds, and each further wait is at least twice the one before. One call
sends one request at a time.

Two limits end a call:

| Limit | Default | Change it with |
| --- | --- | --- |
| refused attempts and the pauses between them, in one call | 600 s | `--max-wait SECONDS` (`call`, `check`) |
| one request waiting for its answer | 3,600 s | `--answer-limit SECONDS` (`call`) |

The time an endpoint holds a request before it refuses counts against the
first limit. When a limit is reached the call fails with exit code 3 and says
how long it waited and how often it tried.

A slow answer does not end the call before that second limit. When a request has been running longer than
the answers before it (60 s for the first), you get a line every 30 seconds:

```text
[model] still waiting for the answer of api.mistral.ai: 90 s so far
```

## 5. Is the model good enough?

`check` says whether the endpoint works. `measure` says whether the model
behind it is good enough for the small steps lesscode asks of it:

```sh
lesscode-model measure --endpoint-env ~/.lesscode/model.env
```

It runs 20 trials over a built-in set of four small tasks. Each trial is one
request, checked by the core's parsing and static checks, with at most two
repairs. That is 20 to 60 requests, so run it when you change the model, not
before every use. The report:

```text
task set: built-in
check: the core's parsing and static checks on a copy (parse_result, prepare_candidate, evaluate_tier1_static)
model: zai-glm-5-3 at 127.0.0.1:8765
trials: 5 (quick), 0 not run
first reply passed: 4 of 5 (80 %)
passed within 2 repairs: 5 of 5 (100 %)
per accepted answer: 1.2 calls, 433 output tokens, 2.0 s
verdict: good enough so far
```

The three verdicts of a full run:

| Verdict | Rule | What to do |
| --- | --- | --- |
| good enough direct | at least 15 of 20 first replies passed | use the model as it is |
| good enough with the repair loop | fewer than that, and at least 18 of 20 passed within two repairs | use it; expect more than one request per answer |
| not good enough as is | fewer than 18 of 20 passed even with repairs | choose another model, or put an optimiser around the instruction |

Read the verdict as a floor. On the built-in set four quite different models
all came out "good enough direct"
([R110](research/2026-11-14/03-model-seam-indicator-on-real-models.md)), so
the set cannot rank capable models against each other. The cost per accepted
answer is in the report and does not enter the verdict. A verdict holds only
for the task set and the check named in the report.

`--quick` runs 5 trials and gives a coarser answer: "good enough so far" when
all passed, "not good enough" when at most two passed, "undecided" between.
If more than a fifth of the trials could not run because the endpoint failed,
there is no verdict.

| Option | Meaning |
| --- | --- |
| `--trials N` | the number of trials (default 20) |
| `--quick` | 5 trials and the coarser verdicts |
| `--task-set DIR` | your own tasks in place of the built-in set |
| `--out FILE` | also write the report as JSON to this file |

Exit codes: 0 for a verdict that says good enough, 4 for one that does not
(or "undecided"), 3 for no verdict, 2 for a command line or endpoint file
that cannot be used.

## 6. `regenerate run` and the second binary

`lesscode-core regenerate run` starts `lesscode-model` for its one model call.
The notices above appear on your terminal while it runs. The receipt of the
turn records what was sent: the host, the model, the output limit, and the
reasoning level and temperature only if they were sent.

- `--model-env FILE` names the endpoint file, as `--endpoint-env` does above.
- `--temperature` is sent when you give it. Without it no temperature is sent.
- The reasoning level comes from the endpoint file. `--effort` and
  `--thinking-display` are gone; the command refuses them.

If `lesscode-model` is not installed, the command ends with exit code 3 and
says where it looked (the line starts with the label you gave the turn, here
`p1`):

```text
p1 failed: the model commands need lesscode-model, which was not found: LESSCODE_MODEL_BIN is not set, and lesscode-model is neither beside this program in /home/you/.local/bin nor in a directory of the search path
```

Every other command of `lesscode-core` works without it.

## 7. Has the endpoint changed?

A provider can swap the model behind a name, cut replies short, refuse more
requests or slow down, and your results change with it. `lesscode-model guard`
tells whether the endpoint got worse than it was when you adopted it. It
compares six measures with a reference kept in your project, within
tolerances measured on the unchanged endpoint.

### Adopt a reference

Run this once, on an endpoint you trust:

```sh
lesscode-model guard adopt --endpoint-env ~/.lesscode/model.env --point built-in
```

`--point` names the place in your project that uses the model. With the
built-in task set, call it `built-in`. The command makes 41 measurements, one
call at a time: 11 of 20 trials, 20 of 5 and 10 of 40, 720 trials in all.
Each trial is one task of the set, judged by the core's checks, with at most
two repairs. On one hosted model this took 796 calls and 34 minutes, so
weigh the cost before you start. It stops at 1,000 calls unless you set
`--max-calls`.

It prints its plan before the first call, then one line per measurement, then
the tolerances. Against the stub endpoint of the test suite it starts and ends
like this:

```text
adopting a reference for built-in: 41 measurements, 720 trials (11 of 20, 20 of 5, 10 of 40), one call at a time, at most 1000 calls
measurement 1 of 41 (20 trials): first reply passed 20 of 20, passed 20 of 20, 0 not run, 0 of 20 answered calls cut off, median 0.0030 s per call; 20 calls so far
...
tolerances for 40 trials, from 10 measurements: first-reply share 0.0250, share passed within repairs 0.0250, share of trials not run 0.0500, share of answered calls cut off 0.0500, calls per accepted answer 0.1000, median seconds per answered call 0.1000
reference written to .lesscode/endpoint/built-in.json
```

The reference file is `.lesscode/endpoint/<point>.json` in the directory you
run the command in. Commit it with your code. It holds:

- a fingerprint: a hash over the task set, the check, the number of repairs,
  the model name sent, the request style, the reasoning level and the
  endpoint's host. The host goes into the hash only, and the key is never
  read;
- the reference: the eleven measurements of 20 trials counted as one (220
  trials), with the model name the endpoint reported;
- every measurement, and the tolerances with the rule they follow.

Each time a command reads the file, it computes the tolerances again from the
measurements and refuses a file whose stated tolerances differ.

`adopt` writes nothing else in the project. It keeps the records of its calls
in `--records DIR` if you give one, and otherwise in a temporary directory it
removes at the end. It writes no reference, and ends with exit code 3, when a
measurement had more than a fifth of its trials not run, when the endpoint
reported more than one model name, or when it reached the call limit.

### Check the endpoint

```sh
lesscode-model guard check --endpoint-env ~/.lesscode/model.env --point built-in
```

The command makes a short check of 5 trials. If a measure lies outside its
tolerance, it makes one full measurement of 20 trials and decides on that. It
prints the verdict, what moved, and each measure with its value, the
reference and the tolerance. Here the stub endpoint held every answer for
0.4 s:

```text
verdict: endpoint lowered the process
moved: median seconds per answered call: 0.4045, reference 0.0030, tolerance 0.2667, limit 0.0038
results made under this verdict are marked not valid and not stable
reference: point built-in, 220 trials, adopted 2026-12-05T08:48:37Z by lesscode-model 0.1.0
short check (5 trials, held against the tolerances for 5):
  first-reply share: 1.0000 (reference 1.0000, tolerance 0.2000)
  ...
```

To check a run you have already made, add `--run-counts FILE --run-record
FILE`. The counts are a JSON object with `trials`, `not_run`, `first_passed`
and `passed`; the file that `measure --out` writes will do. The record is the
file your run's calls wrote through `call --record PATH`. The guard takes the
calls, the replies cut off, the time and the model names from it, compares
the run as well, and makes its short check after the run. A run of fewer than
five trials is shown and not compared. A run of another size is held against
the tolerances of the largest of 5, 20 and 40 that is not above it.

`--out FILE` writes the same report as JSON. Put it into every report whose
results rest on model output. `check` writes nothing else in the project.

| Option | Meaning |
| --- | --- |
| `--point NAME` | the place in the project that uses the model; names the reference file |
| `--task-set DIR` | your own tasks in place of the built-in set, as for `measure` |
| `--reference FILE` | the reference file, in place of `.lesscode/endpoint/NAME.json` |
| `--records DIR` | `adopt`: keep the records of its calls here |
| `--max-calls N` | `adopt`: stop at N calls and write no reference (default 1,000) |
| `--run-counts FILE` and `--run-record FILE` | `check`: the counts and the record of a run already made |
| `--out FILE` | `check`: also write the report as JSON |

### The six measures

| Measure | Worse when | Tolerance |
| --- | --- | --- |
| first-reply share: first replies that passed, of the trials run | lower | a distance |
| share passed within repairs | lower | a distance |
| share of trials not run, because the endpoint failed | higher | a distance, at least two trials' worth |
| share of answered calls cut off at the output limit | higher | a distance, at least two trials' worth |
| calls per accepted answer | higher | a fraction of the reference value |
| median seconds per answered call, waits included | higher | a fraction of the reference value |

Each tolerance is the largest distance of an unchanged measurement of that
size from the reference, plus one trial's worth for a share (1/5, 1/20, 1/40)
or 0.1 for the last two measures. A tolerance of 0.2667 on the time means
26.67 % above the reference. Only a change for the worse counts: an endpoint
that got better passes. A model name that the reference does not hold is a
breach at once, with no further measurement.

### The three verdicts

| Verdict | When | Exit code | What to do |
| --- | --- | --- | --- |
| endpoint as at the reference | no measure lies outside its tolerance | 0 | nothing |
| endpoint lowered the process | a measure moved, in the full measurement too, or another model name was reported | 5 | treat the results as not valid; find out what changed; adopt again only if you accept the endpoint as it is now |
| no valid reference | there is no reference file, or it was made on another task set, check, model, request style, reasoning level or host | 5 | adopt a reference with `guard adopt` |

The guard never stops a run; it marks the results. No other outcome of
`lesscode-model` ends with exit code 5. An endpoint that cannot be reached
shows as trials not run, so it ends with 5 as well. Exit code 2 means that the
command line, the endpoint file or the reference file is unusable, for
example a file whose tolerances do not follow from its measurements. A check
costs 5 trials, and 20 more when something moved.

### What the guard does not catch

- A slightly weaker model. In tests with a simulated endpoint, a model whose
  first reply passed 70 % of the time instead of 85 % was caught in 4 of 20
  checks.
- A change smaller than the spread measured at adoption. The tolerances come
  from one adoption, and a day with more refusals may lie outside them; the
  floor of two trials covers one or two failed trials, no more.
- Anything the task set does not ask for. With the built-in set the reference
  describes four small rewrites. A model that passes that set almost every
  time gets narrow tolerances, and a harder set of your own widens them.
- A change that comes and goes between two checks, when you give no counts of
  the run.
- Why the endpoint changed. The verdict names what moved, not the cause.

## For callers: one request, one answer

`lesscode-model call` is the form programs use. It reads one JSON request on
standard input and writes one JSON answer on standard output; notices and the
reason of a failure go to standard error.

```sh
echo '{"protocol": 1, "purpose": "example", "system": "Answer in one word.", "user": "Capital of France?", "max_output_tokens": 200}' \
  | lesscode-model call --endpoint-env ~/.lesscode/model.env
```

The answer is `{"protocol": 1, "ok": true, "reply": {...}}` with the text, the
stop reason, the token counts, the seconds, the waits, the settings that were
sent and, when the endpoint named one, the model it answered with
(`reported_model`), or `{"protocol": 1, "ok": false, "error": {"kind": ..., "reason": ...}}`.
Exit codes: 0 answered, 3 the call failed, 2 the request or the command line
could not be used. `--record PATH` appends one line per call to a file; the
line holds no key and no prompt text. It names the model that was sent and,
when the endpoint named one, the model it reported, and it gives the seconds
to the millisecond.
