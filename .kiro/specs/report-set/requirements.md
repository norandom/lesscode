# Requirements: the report set

Generated 2026-11-26, 18:20 (Europe/Berlin) from the [brief](brief.md) and the owner's three
decisions of that day. Approved by the owner on 2026-11-26, with the six points below.
Evidence: [R199](../../../docs/research/2026-11-26/03-progress-report.md) (a report of six reworks in
three projects, put together by hand), [R178](../../../docs/research/2026-11-23/15-run-page-group-6.md)
(the report of one step on the page, with handed-in measures),
[R179](../../../docs/research/2026-11-23/16-run-page-group-7.md) (several reports listed, names left
out of the page).

**Amended 2026-11-27, about 14:30 (Europe/Berlin); approved by the owner about 14:40 ("approved"),
with the six points below.** The owner
rejected the look of the first PDF and accepted a rebuilt structure at the fourth look ("good
structure"), with the rule that a refactoring which does not simplify is a finding, not a failure.
Evidence: [R202](../../../docs/research/2026-11-27/03-report-structure-and-vocabulary.md), proposal
and the owner's decisions in [report-structure-amendment.md](report-structure-amendment.md). One
criterion comes from the owner's decision on model endpoints the same day
([R203](../../../docs/research/2026-11-27/04-llm-iteration-and-endpoint-guard.md)). Changed: 1.2,
1.4, 3.7 (new), 4.3 and 4.4 (replaced by 4.11 to 4.18), 4.5, 6.6, 9.5 and 9.6 (new), Requirements 10
to 13 (new). The approved text stays readable where it was replaced.

## Points proposed for approval with the amendment of 2026-11-27

1. **4.3 and 4.4 are replaced.** The page no longer sets every lens of every step side by side, and
   no longer repeats a step's report. It states its result first, then each refactoring as
   Simplicity, Safety and Cost, with bars before and after; the full tables move to appendices
   (4.11 to 4.18). Nothing is dropped from the document, so 6.1 holds.
2. **The vocabulary is strict.** The page prints no label of a dimension, metric, verdict, result or
   kind of evidence that is not a term of `.kiro/vocabulary.toml`. A count without a term is
   allowed only as a marked custom metric with its own definition, and it enters no sum
   (Requirement 10). The vocabulary does not grow for counts made once for one refactoring.
3. **A definition that is not checked against the code is not printed.** Five definitions are
   marked "verify" today; the glossary needs them checked first (10.8).
4. **Project name and title come from the notes file.** A run's report holds neither. A run
   without them is refused with the reason, as in the prototype (11.6). The alternative is to
   take the repository's folder name and print "not stated" for the title; it was not built.
5. **Model-driven work shows the endpoint check** (Requirement 13). Today's inputs come from
   commands that make no model call, so for them the page shows nothing about an endpoint. The
   check itself is specified later, as an amendment of `model-seam` (owner, 2026-11-27).
6. **Requirement 8 and the owner's decision 2 stand.** The run page, the reports of `step plan` and
   `step check`, the README and `docs/steps.md` keep their present words until a follow-up spec.

## Project Description (Input)

**Who has the problem.** The owner, and after the owner a developer or maintainer who wants to see
what several reworks did to a codebase: through the six lenses, before and after, with the drawings.

**Current situation.** The progress report of 26 November was put together by hand. An agent copied
numbers from research entries into a page and joined the drawing data with a script written for that
one occasion. In the tool, `step plan --page` and `step check --page` each write one HTML file with
the run's data inside it; the data is not written as a file of its own and the page cannot load one.
`step check --measures <file>` takes handed-in rows for the state and local-complexity lenses.
`step reports` lists finished reports on one page and can leave a project's names out of the page; it
does not set the lenses of several steps side by side. No export to PDF exists.

**What should change.** One command writes a single self-contained file that holds several steps of
several projects, and a page with that data inside it. The page can also load another such file. The
page can be saved as PDF, by a control in the page and unattended by a command.

## Points proposed for approval with this document

1. **A step may enter a set from handed-in numbers alone.** Four of the six reworks of R199 have no
   verdict of `step check` (the two Python subsystems, the clipboard lease, the batch progress as
   first recorded). Without this point the report of 26 November cannot be made again. Such a step is
   marked as not judged by the tool, on the page and in the PDF (Requirement 2).
2. **Cost is run time only.** A set holds how long a step's run took where the run recorded it. It
   holds no model spend, because these runs call no model. This answers the brief's second open
   question with the smaller option.
3. **The PDF command names the browsers it can drive, and Firefox need not be among them.** Which
   browsers is for the design. The requirement is that the command says which it looks for and
   refuses plainly when none is there (Requirement 7).
4. **The example set in the repository is the six reworks of R199**, with the Python project shown
   by counts only.
5. **`step reports` stays as it is.** A set does not replace the list. Whether it should later is
   not decided here.
6. **Notes are plain text.** The page shows them as text and interprets no markup in them.

## Introduction

Lesscode judges one step at a time and writes one report per run. A person who wants to show what a
series of reworks did, across files and across projects, has no single thing to open or to send. The
report of 26 November showed that such a report is wanted and what belongs in it: for every rework
the six lenses before and after, the planted faults the tests notice, the drawing of functions and
calls, the shapes of a value's state, and a few sentences that say what it means.

This feature gives lesscode a file that holds all of that for a set of reworks, a page that draws it,
and a PDF of that page.

Terms. A *step* is one rework with a state before and a state after, as in `step check`. A *lens* is
one of the six measures of a rework named in the
[lesscode-metrics brief](../lesscode-metrics/brief.md). A *report set*, or *set*, is one file that
holds one or more steps with their lenses, faults, drawings and notes. The *set page* is the page
that shows a set. A number is *handed in* when it was measured outside the tool and given to it in a
file. A *note* is text a person or an agent wrote. A project is *shown by counts only* when none of
its file, function or type names may appear.

*Amended 2026-11-27.* The words the set page and its PDF print are the terms of the vocabulary
`.kiro/vocabulary.toml` (owner's decision 1). A step is printed as a *refactoring*; a lens is a
*dimension*, which has *metrics*; the six lenses are grouped as *Simplicity* (mutable state, function
complexity, call graph), *Safety* (behaviour preservation, test strength) and *Cost* (size). A number
is *measured* when lesscode ran the command named beside it and *reported* when it was handed in. A
project shown by counts only is printed as an *anonymized project*. In this document "step" and "lens"
keep their meaning; the criteria added on 2026-11-27 use the vocabulary's words. The *head* is the
part of the first sheet that names who and what the report is about.

## Boundary Context

- **In scope**: the report set as a file; the command that makes a set from the outputs of finished
  runs, handed-in numbers and notes; leaving a project's names out of a set; the set page with a set
  inside it; loading another set in the page; the page's layout for print and its control for saving
  as PDF; a command that writes the PDF unattended; documentation and one example set.
- **Out of scope**: what the commands measure or judge; measuring state or local complexity in the
  tool; writing notes; any model call; a server for the set page; a PDF made without a browser;
  editing a set in the page; uploading or sharing.
  *Amended 2026-11-27:* in scope also are the vocabulary of the report and its glossary, the head with
  the code a report is about, and the three widths of one report. Out of scope also are renaming the
  words of the run page and of the other commands (owner's decision 2) and the endpoint check
  itself, which the set only reads (Requirement 13).
- **Adjacent expectations**: `step plan`, `step check`, `step protect result` and `step reports`
  behave as today, with the same output, exit codes and receipts. The set reads what those commands
  wrote and runs nothing of the project. The live run page and its states are not changed. The
  skill that guides an agent through a rework may tell it to write notes and build a set.

## Requirements

### Requirement 1: One file that holds a set of reworks
**Objective:** As someone who wants to show what several reworks did, I want all of it in one file,
so that I can keep it, send it and have it drawn again later.

#### Acceptance Criteria
1. The report set shall be one file that holds one or more steps and needs no other file to be
   shown.
2. The report set shall hold for each step the project, the scope, the commits before and after,
   the outcome, and for each of the six lenses the measures before and after with the direction
   that was expected.
   *Amended 2026-11-27:* for each refactoring the report set shall also hold its title and the code
   it is about (Requirement 11). Each measure is a metric named by its term, with its dimension,
   the values before and after, the expected change, the result and the evidence (Requirement 10).
3. The report set shall hold for each number where it is from: the command that produced it and the
   version of the tool, or that it was handed in and by which command it was counted.
4. Where a lens of a step was not measured, the report set shall say so for that lens and shall not
   leave the lens out.
   *Amended 2026-11-27:* the set shall say so per dimension; the page shows it as one line per
   refactoring (4.16), not as a row per metric.
5. Where planted faults were run for a step, the report set shall hold per function how many were
   noticed, not noticed and written off, before and after.
6. Where the functions and calls of a step's scope were measured, the report set shall hold what is
   needed to draw them before and after.
7. Where the shapes of a type were handed in for a step, the report set shall hold which can be
   written, which the code reaches and which the tests see.
8. Where a run recorded how long it took, the report set shall hold that time for the step.
9. The report set shall name its format's version, the version of the tool that wrote it and the
   inputs it was made from.
10. If a file that is given as a report set has a newer format version, a missing required part or
    a part the format does not know, then the tool shall refuse it, name the part and change
    nothing.

### Requirement 2: Making a set from finished runs
**Objective:** As a developer, I want one command to put the results of my runs into a set, so that
no number is copied by hand.

#### Acceptance Criteria
1. When the person names the outputs of one or more finished runs, the tool shall write one report
   set that holds one step for each, in the order they were named.
2. When the person names only one finished run, the tool shall write a set of one step.
3. Where the person hands in numbers for a step that the tool did not measure, the tool shall put
   them into that step and mark them as handed in.
4. Where a step is given by handed-in numbers alone, the tool shall take it into the set and mark
   the step as not judged by the tool.
5. Where the person names a file of notes, the tool shall put each note into the set at the place
   the file names: the set as a whole, or one step.
6. The tool shall run none of the project's commands and change no file of any project while it
   makes a set.
7. When the same inputs are given again, the tool shall write a set with the same content.
8. If an input cannot be read, belongs to a run that did not end, or contradicts another input
   about the same step, then the tool shall write no set, name the input and the reason, and end
   with an exit code that is not 0.
9. If the place for the set already holds a file, then the tool shall refuse to overwrite it unless
   the person asked for that.
10. The tool shall take a step that was refused, or in which a lens got worse, into the set in the
    same way as any other.

### Requirement 3: A project shown by counts only
**Objective:** As the owner of a project whose code may not be shown, I want its names out of
everything that leaves my machine, so that I can still show what a rework did to it.

#### Acceptance Criteria
1. Where the person names a project to be shown by counts only, the tool shall write no file,
   function or type name of that project into the report set, and shall put a number in its place.
2. Where a project is shown by counts only, the report set shall hold no source text, no command
   and no path of that project.
3. The report set shall keep the counts, the lenses, the faults per function and the drawing of
   functions and calls for such a project, with the same number standing for the same name
   throughout the set.
4. The report set shall say for each project whether it is shown by counts only.
5. If a note contains a name that was left out of the set, then the tool shall refuse to make the
   set and shall name the note and the word.
   *Amended 2026-11-27 by the owner, after the prototype gate
   ([R200](../../../docs/research/2026-11-27/01-report-set-prototype-gate.md)):* where the name is
   also an everyday word that the page uses in its own text, the tool shall make the set and shall
   warn, naming the note and the word. As first written, the criterion refused the note "The first
   run of the tests took longer." because the project has a function named `run`.
6. While a set says that a project is shown by counts only, the set page and its PDF shall show for
   that project only what the set holds.
7. *Added 2026-11-27.* Where a project is shown by counts only, the report set shall hold neither its
   repository nor its branch, and the set page shall print "withheld" in their place, since a path
   or a branch name can carry the project's name.

### Requirement 4: The page of a set
**Objective:** As someone who reads a report, I want one page that shows the whole set, so that I
see first what changed across the reworks and then each rework by itself.

#### Acceptance Criteria
1. When the tool writes a report set, it shall also write the set page as one file with that set
   inside it, where the person asked for the page.
2. The set page shall display from disk without the tool and without any request to another
   machine.
3. ~~The set page shall show first the steps of the set side by side, with for each step the project,
   the outcome and each lens before and after.~~ *Replaced 2026-11-27 by 4.11 to 4.14.*
4. ~~The set page shall show for each step what the report of that step shows today: the lenses with
   the expected direction and whether each moved that way, the planted faults per function on both
   sides, the drawing of functions and calls before and after to one scale, and the shapes of a
   type's state.~~ *Replaced 2026-11-27 by 4.15 to 4.18.* The drawing of functions and calls before
   and after to one scale and the shapes of a type's state stay; they are part of 4.15.
5. The set page shall mark every lens that was not measured as not measured, every number that was
   handed in as handed in, and every step that the tool did not judge as not judged.
   *Amended 2026-11-27:* a dimension that was not measured is named in one line (4.16); a number
   handed in is marked "reported", one that lesscode measured "measured"; a refactoring without a
   verdict of lesscode is marked "not judged".
6. The set page shall show a step that was refused, or in which a lens got worse, as prominently as
   one that was accepted.
7. The set page shall show notes as text, marked as written by hand, and shall interpret nothing in
   a note or in any other text of a set as markup or as a program.
8. The set page shall name the tool's version, when the set was made and the inputs it was made
   from.
9. The set page shall be readable in a light and in a dark colour scheme and at the width of a
   phone, and every control on it shall be reachable and usable by keyboard.
10. Where the person did not ask for the page, the tool shall write the set and no page.
11. *Added 2026-11-27.* The set page shall open with a title that states the result of the set in
    one sentence made from its data: how many refactorings in how many projects, in how many the
    test suite passed at both revisions, in how many simplicity improved, how many carry a verdict of
    lesscode and how many rest on reported numbers.
12. *Added 2026-11-27.* Under the head and the code it is about (Requirement 11), the set page shall
    show a summary with six headline numbers: refactorings, simplicity improved, test suite passed
    before and after, accepted by lesscode, values measured by lesscode, and functions with no
    killed mutant. The summary shall state the limit of the evidence in words: how many values are
    reported and not measured, and that an acceptance in a function with no killed mutant before
    means only that nothing got worse there.
13. *Added 2026-11-27.* After the summary, the set page shall show one row per refactoring with its
    project, scope, verdict, evidence and the overall result of each group (Simplicity, Safety,
    Cost) with the number of metrics behind it, without repeating the metrics' values.
14. *Added 2026-11-27.* The overall result of a group shall be one of improved, mixed, worse,
    unchanged and not measured. The set page shall show it as a mark beside its word and not by
    colour alone, and shall give "mixed" and "unchanged" a neutral mark: a refactoring that does not
    simplify is a finding, not a failure.
15. *Added 2026-11-27.* Then the set page shall show a short guide to reading the report, the notes
    marked as written by hand, and one block per refactoring headed by its number, title, project
    and verdict, in the same order in every block: Simplicity, Safety, Cost, and the drawings of
    functions and calls before and after to one scale, and of the shapes of a type's state, each with
    a caption that says what changed.
16. *Added 2026-11-27.* In a block, the set page shall show only the metrics whose values it has, and
    shall name the dimensions that were not measured in one line.
17. *Added 2026-11-27.* For every metric with a value before and after, the set page shall draw
    horizontal bars before and after: in the summary summed over the refactorings that have the
    metric, and in each block. Each metric shall be drawn to its own scale, and the figure shall say
    so. A custom metric shall be in no sum. A metric that moved against the expected change shall be
    drawn as prominently as one that moved with it.
18. *Added 2026-11-27.* In the body each value shall appear once. The table of all metrics with the
    command that measured each, the mutation results per function, the glossary and the provenance
    of the set shall be appendices, and the body shall show only the functions whose mutation result
    changed.

### Requirement 5: Loading another set in the page
**Objective:** As someone who was sent a report set, I want to open it in a page I already have, so
that I need not run the tool to read it.

#### Acceptance Criteria
1. When the person picks a report set in the set page or drops one on it, the set page shall show
   that set in place of the one it showed.
2. The set page shall say at all times which set it shows: the one it was written with, or the name
   of the file that was loaded.
3. If a file that is loaded is not a report set the page can show, then the set page shall keep
   showing the set it showed, and shall say what is wrong with the file in words that name the part.
4. The set page shall send no part of a loaded set to another machine.
5. When a loaded set says that a project is shown by counts only, the set page shall show it as it
   would show the same set written into it.
6. When the page is opened again from disk, the set page shall show the set it was written with.

### Requirement 6: Print and saving as PDF from the page
**Objective:** As someone who has to hand a report to people who will not open a page, I want a PDF
of it, so that the report can be attached, filed and printed.

#### Acceptance Criteria
1. When the set page is printed, it shall lay itself out for paper: every lens, table, drawing and
   note that the page shows is on the paper, and no control is.
2. When the set page is printed, it shall print what is folded shut on the screen as if it were
   open.
3. When the set page is printed, it shall not cut a drawing or a row of a table across two sheets.
4. When the set page is printed, it shall print in the light colour scheme, whatever the screen
   shows.
5. The set page shall have one control that starts saving the page as PDF through the browser.
6. The printed page shall name on its first sheet the set, when it was made and the version of the
   tool that wrote it.
   *Amended 2026-11-27:* the first sheet shall hold the title, the head, the code the report is
   about and the summary (4.11, 4.12, Requirement 11). Where the table of refactorings does not fit
   on it as well, the first sheet shall still hold the title, the head and the summary.
7. Where a project is shown by counts only, the printed page shall show no more of it than the
   screen does.

### Requirement 7: The PDF by command
**Objective:** As a developer, I want the PDF written by a command, so that a pipeline can produce
the report without a person at a browser.

#### Acceptance Criteria
1. When the person asks for the PDF of a report set, the tool shall write one PDF file at the place
   named and end with exit code 0.
2. The PDF shall hold what the printed set page holds, with every drawing in it.
3. The tool shall open no window, ask nothing and need no network while it writes the PDF.
4. The tool shall install nothing. It shall use a browser that is already on the machine, and its
   documentation shall name the browsers it can use and how to point it at one.
5. If no browser it can use is found, then the tool shall write no PDF, say which browsers it
   looked for and where, and end with an exit code that is not 0 and differs from that of a refused
   set.
6. If the browser does not finish within the time the tool allows, or ends without a PDF, then the
   tool shall write no PDF, say so, leave no browser running, and end with an exit code that is not
   0.
7. If the place for the PDF already holds a file, then the tool shall refuse to overwrite it unless
   the person asked for that.
8. The tool shall write the PDF on Windows and on Linux.

### Requirement 8: Unattended, and nothing else changes
**Objective:** As someone who runs lesscode in a pipeline, I want the new commands to behave like
the others, so that I can script them and trust that the old ones are as they were.

#### Acceptance Criteria
1. The commands of this feature shall take everything they need as arguments and files, shall ask
   nothing, and shall answer by exit code.
2. The commands of this feature shall print where they wrote each file.
3. Where a run is started without asking for a set, the tool shall write no set and behave as it
   does today.
4. The reports of `step plan` and `step check` and the list of `step reports` shall be the same
   with this feature as without it.
5. The commands of this feature shall write only at the places the person named.

### Requirement 9: Documentation and an example
**Objective:** As a developer who meets this for the first time, I want to see a set and how to
make one, so that I can make my own.

#### Acceptance Criteria
1. The documentation of the step commands shall describe how to make a set, how to leave a
   project's names out, how to write notes, how to load a set in the page and how to get the PDF,
   with one command for each.
2. The documentation shall describe the format of a report set well enough that a set can be
   written by another program.
3. The repository shall hold one example set and the page made from it.
4. The tool's own checks shall make the page and the PDF from the example set, so that the example
   cannot fall behind the format.
5. *Added 2026-11-27.* The documentation shall describe the vocabulary and how a step file names a
   metric by its term, how to state a custom metric, the author, a project's name and a
   refactoring's title, and how to ask for each of the three widths of Requirement 12.
6. *Added 2026-11-27.* The tool's own checks shall make the example at the three widths: across
   projects, for one project, and for one refactoring.

### Requirement 10: The words of the report come from a vocabulary
*Added 2026-11-27.*
**Objective:** As a programmer who was sent the report and does not know lesscode, I want every word
of it to be a term with one definition, so that I can check each claim against the code and look up
any word without leaving the document.

#### Acceptance Criteria
1. Every label of a group, dimension, metric, verdict, result, expected change, kind of evidence and
   part of the head that the set page prints shall be the label of a term of the vocabulary
   `.kiro/vocabulary.toml`.
2. The report set shall hold the terms it uses, with their labels and definitions, so that the set
   page needs no other file to print them.
3. A step file shall name each metric by the id of its term. The tool shall map a row of a run's
   report to a term by the term's label and alternative labels.
4. Where a count has no term, the report set shall hold it as a custom metric with its own label and
   definition, and the set page shall mark it as custom.
5. If a step file names a term the vocabulary does not have, or a metric under a dimension that is not
   its parent, then the tool shall write no set, name the step file and the term, and end with an
   exit code that is not 0.
6. The set page and its PDF shall carry a glossary of the terms the set uses, and only those.
7. The tool's own checks shall fail when the set page prints such a label that is not a term of the
   vocabulary, and when the vocabulary does not pass the validator of its format.
8. The glossary shall print no definition that is marked in the vocabulary as not yet checked against
   the code that computes the number.
9. The present words of the run page and of the reports of `step plan` and `step check` shall be
   alternative labels of their terms, so that old and new resolve to the same term.

### Requirement 11: Who and which code the report is about
*Added 2026-11-27.*
**Objective:** As someone who reads a report, I want to see first which projects, which author,
which tool and which commits it is about, so that I can find the code it describes.

#### Acceptance Criteria
1. The set page shall show in its head the projects, the author, the tool that measured with its
   version, the program that wrote the set where it is another one, and the date the set was made.
2. The author shall be stated in the notes file. Where no author is stated, the report set shall
   hold none and the set page shall print "not stated".
3. The report set shall hold for each refactoring the repository, the branch, the commit before, the
   commit after and whether there were uncommitted changes, taken from the run's record or from the
   step file. What neither records shall be printed as "not stated".
4. Where the set holds several refactorings, the set page shall show the code they are about as one
   row per refactoring directly under the head.
5. Where the set holds one refactoring, the set page shall show the code it is about in the head.
6. The tool shall take a project's name and a refactoring's title from the notes file. If a run
   that is named for the set has no project name and title there, then the tool shall write no set,
   name the run and what is missing, and end with an exit code that is not 0.

### Requirement 12: One report at three widths
*Added 2026-11-27.*
**Objective:** As someone who reports on refactorings, I want the same report for one run, for one
project and across projects, so that I need to learn only one format.

#### Acceptance Criteria
1. From the same inputs, the tool shall make a set of all of them, a set of the refactorings of one
   project the person names, or a set of the one refactoring the person names.
2. The set page shall take its width from what the set holds and shall need no setting for it.
3. Where the set holds one refactoring, the set page shall show the refactoring's own headline
   numbers (verdict, simplicity, test suite result, mutants killed, values measured, functions with
   no killed mutant), and no table of refactorings and no sum.
4. Where the set holds the refactorings of one project, the title and the headline numbers shall name
   the project, and the table of refactorings shall have no column of projects.
5. A narrowed set shall number its refactorings from 1 and shall hold none of the notes about the
   whole set.
6. If the project or the refactoring the person names is not among the inputs, then the tool shall
   write no set, name what was not found, and end with an exit code that is not 0.

### Requirement 13: Work in which a model took part
*Added 2026-11-27, from the owner's decision on model endpoints
([R203](../../../docs/research/2026-11-27/04-llm-iteration-and-endpoint-guard.md)).*
**Objective:** As someone who reads a report of work in which a model wrote part of a refactoring, I
want to see whether the model's endpoint was checked and what the check found, so that I know
whether the results are valid.

#### Acceptance Criteria
1. Where the record of a refactoring says that a model's output went into it and holds the verdict
   of the endpoint check, the report set shall hold that verdict with the numbers it compared, and
   the set page shall show it beside the refactoring's verdict.
2. Where a model's output went into a refactoring and no verdict of the endpoint check is recorded,
   the set page shall print "endpoint not checked" beside the refactoring's verdict.
3. Where the endpoint check found that the endpoint lowered the process, the set page shall mark the
   results made under it as not valid and shall count them apart from the others in the headline
   numbers.
4. Where no model's output went into a refactoring, the set page shall show nothing about an
   endpoint for it.
