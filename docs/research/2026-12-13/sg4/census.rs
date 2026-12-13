// Append to the frozen model/tests/measure.rs to reuse its scripted helpers.
#[test]
fn sg4_census() {
    use lesscode_model::guard::TrialCounts;
    use std::io::Write;
    let mut out = std::fs::File::create(std::env::var("SG4_OUT").unwrap()).unwrap();
    let mut visit = |word: &str, empty: bool| {
        let mut set = two_tasks();
        if empty {
            set.tasks.clear();
        }
        let mut script = VecDeque::new();
        for event in word.bytes() {
            match event {
                b'0' => script.push_back(reply("good")),
                b'1' => script.extend([reply("bad"), reply("good")]),
                b'2' => script.extend([reply("bad"), reply("bad")]),
                b'3' => script.push_back(refused()),
                _ => unreachable!(),
            }
        }
        let mut asked = vec![];
        let counts = measure(
            &mut |request| {
                asked.push(request.user.clone());
                script.pop_front().unwrap()
            },
            &set,
            &mut |_, text| repair::Verdict {
                passed: text == "good",
                reasons: vec!["wrong".into()],
            },
            word.len() as u32,
            1,
        );
        let guard = TrialCounts::from(&counts);
        let mut report = Measured {
            task_set: set.name,
            check: set.check_name,
            host: "stub".into(),
            model: "script".into(),
            repairs: 1,
            quick: false,
            counts,
        };
        let full = report.json();
        assert_eq!(
            serde_json::from_value::<TrialCounts>(full.clone()).unwrap(),
            guard
        );
        let lines = report.lines();
        report.quick = true;
        let row = serde_json::json!({
            "word": word, "empty": empty, "asked": asked, "guard": guard,
            "full": full, "lines": lines, "quick": report.json(), "quick_lines": report.lines()
        });
        writeln!(out, "{row}").unwrap();
    };
    if let Ok(word) = std::env::var("SG4_REPLAY") {
        visit(&word, false);
        return;
    }
    for n in 0..=5 {
        for mut index in 0..4u32.pow(n) {
            let word: String = (0..n)
                .map(|_| {
                    let digit = char::from(b'0' + (index % 4) as u8);
                    index /= 4;
                    digit
                })
                .collect();
            visit(&word, false);
        }
    }
    visit("01230", true);
}
