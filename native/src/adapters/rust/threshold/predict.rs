//! Project trial-counts-v1 solely from the validated decisions and the input.
//! The fixed task, response, billing and presentation rules are covered by
//! the surrounding source pins. No concrete record feeds this projection.
use super::effects::Coverage;
use super::record::{Output, Presentation, Record, Report, Request, Seconds, VERSION};
use super::Gap;

fn location(gap: Gap) -> String {
    format!("src/measure.rs:{}:{}: {}", gap.line, gap.column, gap.reason)
}

fn meaning(tag: &str) -> Result<(&'static str, u8), String> {
    Ok(match tag {
        "NoVerdict" => ("no verdict", 3),
        "GoodEnoughSoFar" => ("good enough so far", 0),
        "GoodEnoughDirect" => ("good enough direct", 0),
        "GoodEnoughWithRepair" => ("good enough with the repair loop", 0),
        "Undecided" => ("undecided", 4),
        "NotGoodEnough" => ("not good enough", 4),
        "NotGoodEnoughAsIs" => ("not good enough as is", 4),
        _ => return Err(format!("src/measure.rs: unknown verdict {tag}")),
    })
}

fn share(part: u32, ran: u32) -> String {
    if ran == 0 {
        return format!("{part} of 0");
    }
    let percent = f64::from(part) * 100.0 / f64::from(ran);
    format!("{part} of {ran} ({percent:.0} %)")
}

impl Presentation {
    fn lines(&self, tag: &str) -> Vec<String> {
        let ran = self.trials - self.not_run;
        let mode = if self.quick { " (quick)" } else { "" };
        // A successful script reply is always accepted on the first attempt.
        // Count-only inputs have no associated billing history.
        let cost = match (self.passed, self.calls) {
            (0, _) => "no answer was accepted",
            (_, 0) => "0.0 calls, 0 output tokens, 0.0 s",
            _ => "1.0 calls, 7 output tokens, 0.5 s",
        };
        let mut lines = vec![
            format!("task set: {}", self.task_set),
            format!("check: {}", self.check),
            format!("model: {} at {}", self.model, self.host),
            format!("trials: {}{mode}, {} not run", self.trials, self.not_run),
            format!("first reply passed: {}", share(self.first_passed, ran)),
            format!(
                "passed within {} repairs: {}",
                self.repairs,
                share(self.passed, ran)
            ),
            format!("per accepted answer: {cost}"),
            format!("verdict: {}", self.verdict),
        ];
        if let Some(why) = &self.why {
            lines.push(format!("  {why}"));
        } else if tag == "NotGoodEnoughAsIs" {
            lines.push("  an optimiser around the instruction is indicated; measure its result with this same command".into());
        }
        lines
    }
}

impl Coverage {
    /// Locate the selected return expression, or the loop guard when
    /// the request prefixes differ. Coordinates are one-based.
    pub(crate) fn decision_site(&self, record: &Record, stop: bool) -> Result<String, String> {
        let at = if stop {
            self.model.stop.at
        } else {
            let (Output::Direct(report) | Output::Script(_, _, _, report)) = &record.output;
            let p = &report.4;
            let counts = [
                p.trials,
                p.not_run,
                p.first_passed,
                p.passed,
                p.quick.into(),
            ];
            self.model.verdict_at(&counts).map_err(location)?.1
        };
        let (start, end) = (at.start(), at.end());
        Ok(format!(
            "src/measure.rs:{}:{}-{}:{}",
            start.line,
            start.column + 1,
            end.line,
            end.column + 1
        ))
    }

    fn report(&self, input: [u32; 5], calls: u32) -> Result<Report, String> {
        let tag = self.model.verdict(&input).map_err(location)?;
        let (words, exit) = meaning(tag)?;
        let [trials, not_run, first_passed, passed, quick] = input;
        let why = (tag == "NoVerdict").then(|| {
            format!("{not_run} of {trials} trials did not run, a verdict allows at most one fifth")
        });
        let debug = match &why {
            Some(reason) => format!("{tag} {{ why: {reason:?} }}"),
            None => tag.to_owned(),
        };
        let json = Presentation {
            task_set: "two".into(),
            check: "the text is good".into(),
            model: "stub-model".into(),
            host: "stub".into(),
            quick: quick == 1,
            repairs: 2,
            trials,
            not_run,
            first_passed,
            passed,
            calls,
            output_tokens: 7 * u64::from(calls),
            seconds: Seconds(f64::from(calls) / 2.0),
            verdict: words.into(),
            why,
        };
        Ok((debug, words.into(), exit, json.lines(tag), json))
    }

    fn script(&self, trials: u32, mask: u32) -> Result<Output, String> {
        let mut requests = Vec::new();
        let mut judgments = Vec::new();
        let mut passed = 0;
        for i in 0..trials {
            if self.model.stop(i - passed, trials).map_err(location)? {
                break;
            }
            let task = if i % 2 == 0 { "a" } else { "b" };
            requests.push(Request {
                purpose: "test".into(),
                system: String::new(),
                user: format!("task {task}"),
                max_output_tokens: 100,
                temperature: (),
                structure: (),
            });
            if mask & (1 << i) == 0 {
                passed += 1;
                judgments.push((task.into(), "good".into()));
            }
        }
        let missing = trials - passed;
        let report = self.report([trials, missing, passed, passed, 0], passed)?;
        let counts = format!(
            "Counts {{ trials: {trials}, not_run: {missing}, first_passed: {passed}, passed: {passed}, calls: {passed}, output_tokens: {}, seconds: {:?} }}",
            report.4.output_tokens, report.4.seconds.0
        );
        Ok(Output::Script(requests, judgments, counts, report))
    }

    pub(crate) fn predict(&self, input: &[u32]) -> Result<Record, String> {
        let output = match *input {
            [trials, mask] if trials <= 6 && mask < (1 << trials) => self.script(trials, mask)?,
            [t, n, f, p, q] => Output::Direct(self.report([t, n, f, p, q], 0)?),
            _ => return Err(format!("{VERSION}: unsupported input {input:?}")),
        };
        Ok(Record {
            observer: VERSION,
            output,
            stderr: vec![],
        })
    }
}
