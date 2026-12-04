# Requirements: the model seam

Generated 2026-11-12 (Europe/Berlin) from the [brief](brief.md). Approved by the owner on 2026-11-12, 18:21.
Evidence: [R102](../../../docs/research/2026-11-12/09-product-path-two-models.md),
[R103](../../../docs/research/2026-11-12/10-model-seam-library-prototype.md),
[R99](../../../docs/research/2026-11-12/06-repair-gate-result.md).

## Points decided with the approval

These were proposals when the requirements were generated. The owner approved them with the document.

1. Reading of "estimated wait time": the tool waits and tells the user how long it expects to wait
   (Requirement 3). Not: a forecast of how long a whole run will take.
2. Total wait for one call before giving up: ten minutes unless the user sets another limit (3.6).
3. Repairs after a rejected answer: at most two, as measured in R99 (6.3).
4. The check command sends one small fixed task and costs one to three calls (5.1, 5.6).

**Amendment 1, 2026-11-12, 18:27 (owner decision).**

The ten minutes of criterion 3.6 count the time spent on refused attempts and the pauses between them.
The time an endpoint takes to answer a call it has accepted is not part of that limit; it has its own
limit of sixty minutes unless the user sets another, and criterion 3.5 covers what the user is told
meanwhile. Where the term "wait" below includes answering time, it is to be read this way in 3.6. The
owner also allowed at most three small calls to the Anthropic endpoint for the first case of 2.7, inside
the existing spend stop.

**Amendment 2, 2026-11-13, 14:21 (owner decision).**

The owner asked for an indicator of how well the model behind the tool performs, for a measure of when
inference is good enough, and for a way to tell whether a DSPy-style algorithm has to be wrapped around a
model or not. Requirement 10 is added. Decided by the owner on the same day: three verdict levels (good
enough direct, good enough with the repair loop, not good enough as is); twenty trials by default and a
quick mode of five; a generic measure with one small built-in task set, so that the next spec can supply
the real task and the step flow as the check. Thresholds come from the runs of 2026-11-10 to 2026-11-12:
first replies accepted 15 of 20 for the model the tool was built against and 7 to 13 of 20 for GLM 5.3;
accepted within two repairs 20 of 20 and 19 to 20 of 20; a model that ended at 15 of 20 with repairs was
not improved by an optimiser (R74, R78, R99). "Which model is better or cheaper" stays out of scope: the
indicator judges one configured model against a task set, it does not rank models.

**Amendment 3, 2026-12-04, about 10:25 (owner decision, by menu: "Approve as proposed").**

Requirement 11, the endpoint guard, is added as proposed on 2026-12-03 from
[R203](../../../docs/research/2026-11-27/04-llm-iteration-and-endpoint-guard.md), with criterion 11.7
as changed after its prototype gate ([R213](../../../docs/research/2026-12-03/01-endpoint-guard-gate.md)).
Its open points stay open (listed under it). Decided in the same menu: the spread of GLM 5.3 is measured
with paid calls for the next gate (about 850 calls), and the seam records the model name the endpoint
reports, in `Reply` and in every record line (11.2, extending 9.1). The gate on the stand-in is assessed
"proceed" for its subset only; production tasks wait for the gate on the real endpoint.

**Amendment 4, 2026-12-04, about 21:10 (owner decision: the design of Requirement 11 "approved").**

The owner approved the design of Requirement 11 as written (design Amendment 13). It rests on the gate's
revision 3 ([R215](../../../docs/research/2026-12-04/02-endpoint-guard-design-revisions.md)), in which the
reference is pooled over the adoption's eleven measurements of 20 trials. Criterion 11.1 is reworded to
say so. Settled by the owner's design decisions of the same day and noted under the requirement: the time
is the median seconds per call; the tolerances of failures have a floor; the exit code is 5; a reference
that does not fit the task set, check, model or endpoint settings gives "no valid reference"; the
optimiser of 11.8 waits for the first integration point that has one.

## Introduction


An adopter who wants a model to do work behind lesscode can today use only the model the tool was built
against. On 2026-11-12 six live turns against three vendors failed for four different reasons before any
answer was used, and a failed turn said nothing on the terminal. The language packs are not the problem:
they are published once with the tool and are its knowledge base. What is missing is the place where the
tool talks to a model.

This feature provides that place, the model seam. An adopter describes one endpoint in one file, and every
endpoint is treated the same way: a vendor's service, another vendor's service, or a service on the
adopter's own machine. When a call has to wait, the tool waits and says for how long it expects to. When a
call fails, the tool says why. Before relying on a model, an adopter can check it once. What a model
returns is used only after the existing checks, because the same request does not give the same answer
twice.

Terms: an *endpoint* is one model service together with the model to use on it. The *endpoint file*
describes it. A *call* is one request to the endpoint and its reply. A *wait* is time spent before an
endpoint accepts or answers a call. The *fence* is the set of existing checks (admission, control cases,
the step flow's verdicts) that decide whether a model's answer is used. A *repair* is a further call that
shows the model its rejected answer and the fence's reasons. The *check command* is what an adopter runs
to find out whether a configured endpoint can be used. A *task set* is a fixed list of requests with the
check that judges their replies. A *trial* is one request of a task set taken through the check with the
repairs allowed. The *measuring command* runs trials and reports the indicator and its verdict.

## Boundary Context

- **In scope**: describing an endpoint; one call that behaves the same on every endpoint; waiting with a
  stated estimate; reasons for failures on the terminal; the check command; the repair loop around a
  caller's own check; the existing model-driven commands using the seam; a record of every call; an
  indicator, per task set, of whether a configured model is good enough alone or with the repair loop.
- **Out of scope**: what the fence checks; the language packs and how they are written; which model is
  better or cheaper; prices; what a model is asked to do with a codebase; showing a model's answer as it
  is produced; a model calling tools.
- **Adjacent expectations**: the step flow and the driver make no model call and are not changed. The
  commands that already send prompts to a model keep their receipts. A later spec decides what a model is
  asked to propose; the onboarding work uses the check command.

## Requirements

### Requirement 1: Describing an endpoint
**Objective:** As an adopter, I want to describe my model service in one file, so that no code and no
command line has to know about it.

#### Acceptance Criteria
1. The model seam shall read an endpoint from one endpoint file that states the request style, the address,
   the model and the key.
2. Where the endpoint file states a reasoning level, the model seam shall send that level with every call.
3. Where a model or a reasoning level is set for one run outside the endpoint file, the model seam shall
   use that value in place of the file's.
4. If the endpoint file is missing or lacks a required entry, then the model seam shall name the file and
   the entry and make no call.
5. If the endpoint file states a request style the model seam does not know, then the model seam shall
   name the styles it knows and make no call.
6. The model seam shall accept an endpoint on the adopter's own machine in the same way as any other.
7. The model seam shall never write the key to the terminal, to a record or into an error message.
8. The model seam shall take no address, model or key from anywhere but the endpoint file and the settings
   of the run.

### Requirement 2: One call on every endpoint
**Objective:** As an adopter, I want the same request to work on whichever endpoint I configure, so that no
endpoint is the reference and the others the exception.

#### Acceptance Criteria
1. The model seam shall offer one call that takes an instruction, a request text and an output limit and
   returns the reply's text.
2. The model seam shall send only settings that the endpoint file, the run or the caller states.
3. When an endpoint delivers a reply's text in several parts, the model seam shall return the text parts
   joined and leave out the model's reasoning.
4. When a reply arrives, the model seam shall report why the model stopped and how many tokens went in and
   out.
5. When a reply was cut off at the output limit, the model seam shall report it as cut off.
6. When a caller asks for a reply in a stated structure, the model seam shall return a reply that has that
   structure or report that it has not.
7. The model seam shall complete the same call on each of these first cases: GLM 5.3 and Mistral Large on
   Mistral's service, `gpt-6.1-sol` on OpenAI's service, one model on Anthropic's service, and two models
   on the owner's local endpoint.
8. The model seam shall contain no rule that names one of these models.

### Requirement 3: Waiting with an estimate
**Objective:** As a user, I want to be told how long a call is expected to wait, so that I know the tool is
working and can decide whether to stay.

#### Acceptance Criteria
1. If an endpoint refuses a call because of a rate limit, then the model seam shall wait and send the call
   again.
2. When the model seam starts a wait, it shall tell the user on the terminal that it waits, for which
   endpoint and for how long it expects to.
3. Where the endpoint states how long to wait, the model seam shall base its estimate on that statement.
4. Where the endpoint states nothing, the model seam shall base its estimate on the waits it has seen in
   this run.
5. While a call has been running longer than the last estimate given, the model seam shall tell the user
   at intervals that it is still waiting and for how long so far.
6. If the total wait for one call exceeds ten minutes or the limit the user set, then the model
   seam shall stop, report the wait and its limit, and fail the call.
7. When a call succeeds after a wait, the model seam shall record how long it waited and how often it
   asked.
8. The model seam shall not start a second call to an endpoint to shorten a wait.

### Requirement 4: Saying why a call failed
**Objective:** As a user, I want a failed call to state its reason where I see it, so that I do not have to
search a file to learn what happened.

#### Acceptance Criteria
1. If a call fails, then the model seam shall write the reason to the terminal.
2. If an endpoint refuses a call with a message, then the model seam shall include the endpoint's message,
   shortened, in the reason.
3. If no reply arrives, then the model seam shall say whether the endpoint could not be reached, refused
   the call or did not answer in time.
4. If a call fails, then the command that made it shall end with an exit code that is not zero.
5. The model seam shall distinguish in its report a failure of the endpoint from an answer the fence
   rejected.

### Requirement 5: Checking a configured model
**Objective:** As an adopter, I want to check my endpoint once before I rely on it, so that I learn in a
minute whether this model can be used.

#### Acceptance Criteria
1. When the user runs the check command, the model seam shall send one small fixed task to the configured
   endpoint.
2. When the reply to the task passes the fence, the check command shall report that the endpoint can be
   used and end with exit code zero.
3. If the endpoint refuses or does not answer, then the check command shall report what was refused, in
   the endpoint's words, and end with an exit code that is not zero.
4. If the reply does not pass the fence after the repairs allowed, then the check command shall report
   which check rejected it and end with an exit code that is not zero.
5. The check command shall report the model that answered, the time taken, the tokens used and any wait.
6. The check command shall make at most three calls.
7. The check command shall change no file of the project it is run in.

### Requirement 6: Repairing a rejected answer
**Objective:** As a user, I want a rejected answer to get a second and third chance with the reasons, so
that a cheaper model reaches a usable answer without anything unchecked getting through.

#### Acceptance Criteria
1. When a caller's check rejects a reply, the model seam shall make a fresh call that shows the request,
   the rejected reply and the check's reasons.
2. When no reply arrived or the reply was cut off, the model seam shall send the request again as it was.
3. The model seam shall make at most two repairs for one request, or the number the caller
   states.
4. When a reply passes the caller's check, the model seam shall stop and return that reply.
5. If no reply passes after the repairs allowed, then the model seam shall return the last reply marked as
   rejected, with the reasons of every attempt.
6. The model seam shall record for every attempt whether it passed, why not, and its tokens.
7. The model seam shall never return a reply as accepted that the caller's check did not pass.

### Requirement 7: The fence stays, and the core stays free of models
**Objective:** As the owner, I want the tool's core to work without any model and every model's answer to
pass the checks, so that the result does not depend on which model was used.

#### Acceptance Criteria
1. The step flow and the driver shall make no call to a model.
2. The step flow and the driver shall work on a machine where the model seam is not installed.
3. The model seam shall hand a model's answer to the caller's check before the answer changes any file.
4. If a caller supplies no check, then the model seam shall refuse to run the repair loop.
5. The model seam shall change nothing in what admission, the control cases or the step flow's verdicts
   decide.

### Requirement 8: The existing model-driven commands
**Objective:** As a user of the commands that already send prompts to a model, I want them to work on my
endpoint, so that I do not need a second configuration or a second tool.

#### Acceptance Criteria
1. The regenerate command shall make its calls through the model seam.
2. The research tooling for guides shall make its calls through the model seam.
3. When the regenerate command completes a turn, its receipt shall state the endpoint's host, the model
   and the settings that were sent.
4. The regenerate command's receipt shall state no setting that was not sent.
5. If a turn of the regenerate command fails, then the command shall write the reason to the terminal as
   well as to the receipt.
6. The model seam shall leave receipts written before this feature readable and verifiable.

### Requirement 9: A record of every call
**Objective:** As the owner, I want every call recorded, so that cost and behaviour of a model can be
compared afterwards without calling it again.

#### Acceptance Criteria
1. When a call ends, the model seam shall record the model, the purpose the caller named, the tokens in
   and out, the time taken, the waits and whether it succeeded.
2. Where the endpoint reports reasoning tokens or cached input tokens, the model seam shall record them.
3. The model seam shall record no key and no part of one.
4. The model seam shall write its records where the caller says, and nowhere else.

### Requirement 10: An indicator of whether a model is good enough
**Objective:** As an adopter, I want a measured answer to whether my model is good enough for a kind of
task, alone or with the repair loop, so that I know whether more has to be built around it before I rely
on it.

#### Acceptance Criteria
1. When the user runs the measuring command, the model seam shall take each request of the task set
   through the task set's check for the stated number of trials, with the repairs allowed.
2. The measuring command shall report, with their counts, the share of trials whose first reply passed
   the check and the share of trials that passed within the repairs allowed.
3. The measuring command shall report the calls, the output tokens and the time per accepted answer, waits
   included.
4. When at least three quarters of the first replies passed, the measuring command shall report the
   verdict "good enough direct".
5. When fewer than three quarters of the first replies passed and at least nine tenths of the trials
   passed within the repairs allowed, the measuring command shall report the verdict "good enough with
   the repair loop".
6. When fewer than nine tenths of the trials passed within the repairs allowed, the measuring command
   shall report the verdict "not good enough as is" and say that an optimiser around the instruction is
   indicated and has to be measured in the same way.
7. The measuring command shall run twenty trials unless the user states another number.
8. Where the user asks for the quick mode, the measuring command shall run five trials and report "good
   enough so far" when all five passed within the repairs allowed, "not good enough" when at most two did,
   and "undecided" otherwise.
9. The measuring command shall state the task set, the check, the model and the number of trials beside
   every verdict.
10. The model seam shall ship one small built-in task set.
11. The model seam shall accept a task set and a check supplied by a caller in place of the built-in one.
12. If a call of a trial fails for a reason of the endpoint, then the measuring command shall count that
    trial as not run and not against the model.
13. If more than one fifth of the trials were not run, then the measuring command shall report no verdict
    and say why.
14. The measuring command shall end with exit code zero for a verdict of "good enough direct", "good
    enough with the repair loop" or "good enough so far", and with an exit code that is not zero
    otherwise.
15. The measuring command shall change no file of the project it is run in.

### Requirement 11: A guard against the endpoint (added 2026-12-04, Amendment 3)
**Objective:** As a person who relies on results made with a model, I want each run to show whether the
endpoint behaved as when its use was adopted, so that a result resting on a changed endpoint is never
reported as valid.

Terms: an *integration point* is a place where lesscode uses a model (for example the planned
simplification step). Its *task set and check* are its own, in the form `measure` takes (10.11). The
*reference* is the measurement recorded when the point was adopted.

#### Acceptance Criteria
1. When an integration point is adopted, the model seam shall record a reference: the full measurements
   of its task set made at adoption, counted as one (10.2, 10.3), the share of trials the endpoint failed,
   the share of answered calls cut off, and the model name the endpoint reported.
   *Reworded 2026-12-04 (Amendment 4); before: "one full measurement of its task set". A single
   measurement of 20 trials hid a weaker model in the gate (R215).*
2. The model seam shall record, for every call, the model name the endpoint reported beside the name it
   sent (extends 9.1).
3. The model seam shall set each tolerance from the measured spread of the unchanged endpoint, at the size
   of measurement it is used for, and shall state each tolerance and the measurements it came from.
4. Before and after a run that uses a model, the model seam shall make a short check of five trials and
   compare it with the reference within the tolerances for five trials.
5. During a run, the model seam shall count the endpoint's failures, the replies cut off, the calls and the
   time from the record of the run's own calls, and compare them with the reference.
6. When the reported model name differs from the reference, the model seam shall report a breach without
   a further measurement.
7. When the short check or the counts of the run lie outside a tolerance, the model seam shall make a full
   measurement and compare it, pooled with the counts of the run, within the tolerances for that pooled
   size.
8. When a full measurement lies outside a tolerance, the model seam shall run the repair loop and the
   optimiser of the integration point within their bounds and measure again.
9. While a measure still lies outside its tolerance, the model seam shall report the verdict "endpoint
   lowered the process", naming each measure that moved, its value, its reference and its tolerance, and
   the results made under it.
10. When no measure lies outside its tolerance, the model seam shall report the verdict "endpoint as at the
    reference" with the measured values.
11. The model seam shall let the run go on after a breach, mark its results as not valid and not stable,
    and end the command with an exit code of its own that no other outcome uses.
12. The model seam shall include the guard's verdict in every report that rests on model output, whether
    the guard passed or not.
13. The model seam shall make no full measurement while the short check and the counts of the run lie
    within their tolerances.

Open with the approval (from the proposal, [endpoint-guard-requirements.md](endpoint-guard-requirements.md)):
the run's work and the reference must be of the integration point's own kind (11.5); a floor for
tolerances of rare failures, sized from the real spread (11.3); the optimiser of 11.8, which no
integration point has yet; the exit code of 11.11 (5 proposed); the verdict words are those of
`report-set`, Requirement 13.

Settled 2026-12-04 (the owner's design decisions and Amendment 4): the floor is two trials' worth for the
shares of trials not run and of calls cut off; the exit code is 5; "the time" of 11.5 is the median
seconds per answered call; a third verdict, "no valid reference", is reported when no reference fits the
task set, check, model and endpoint settings, with the results marked as for a breach. Still open: the
run's work and the reference of an integration point's own kind, and the optimiser of 11.8, both until
the first integration point exists.
