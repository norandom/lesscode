//! The example of `.kiro/specs/report-set` (task 8.1): the six refactorings of the progress report
//! of 26 November, under `docs/examples/report-set/`. `step set` builds the example again from its
//! committed inputs at the three widths, across projects, for drift-rdp and for the display-path
//! refactoring, and each set and page must equal its committed file. The tool's version is the one
//! thing a release changes without changing the example, so the committed set is compared with the
//! running tool's version in place of its own.

mod set_support;

use lesscode_core::dashboard::set;
use lesscode_core::dashboard::text;
use set_support::Scratch;
use std::ffi::OsStr;
use std::fs;
use std::path::{Path, PathBuf};

const EXAMPLE: &str = concat!(env!("CARGO_MANIFEST_DIR"), "/../docs/examples/report-set");

/// The inputs in the order of the set, then the notes file.
const INPUTS: [&str; 6] = [
    "step-1-monitors.json",
    "step-2-envelope.json",
    "step-3-clipboard.json",
    "step-4-batch.json",
    "step-5-shared-frame.json",
    "check.html",
];

/// Each width: the committed file name without its extension, and what narrows it.
const WIDTHS: [(&str, &[&str]); 3] = [
    ("set", &[]),
    ("drift-rdp", &["--only-project", "drift-rdp"]),
    ("display-path", &["--only-step", "6"]),
];

fn example(name: &str) -> PathBuf {
    Path::new(EXAMPLE).join(name)
}

fn input(name: &str) -> PathBuf {
    example("inputs").join(name)
}

/// The committed set, with the running tool's version, as `step set` writes a set and its page.
fn expected(name: &str) -> (String, String) {
    let committed = fs::read_to_string(example(&format!("{name}.json"))).unwrap();
    let mut set = set::read(&committed).unwrap();
    assert_eq!(
        set::write(&set).unwrap(),
        committed,
        "{name}.json is as the tool writes it"
    );
    set.tool.version = env!("CARGO_PKG_VERSION").to_owned();
    (set::write(&set).unwrap(), text::set(&set).unwrap())
}

#[test]
fn the_example_is_made_again_at_three_widths_from_its_committed_inputs() {
    let s = Scratch::new("example");
    for (name, narrow) in WIDTHS {
        let out = s.out(&format!("{name}.json"));
        let mut args: Vec<PathBuf> = INPUTS.iter().map(|i| input(i)).collect();
        args.extend(["--notes".into(), input("notes.json")]);
        args.extend(["--without-names-of", "python-finance"].map(PathBuf::from));
        args.extend(narrow.iter().map(PathBuf::from));
        args.extend(["--out".into(), out.clone(), "--page".into()]);
        let args: Vec<&dyn AsRef<OsStr>> = args.iter().map(|a| a as &dyn AsRef<OsStr>).collect();
        let (code, _, stderr) = s.set(&args);
        assert_eq!(code, Some(0), "{name}: {stderr}");
        assert_eq!(stderr, "", "{name}: no warning");

        let (set, page) = expected(name);
        let made = fs::read_to_string(&out).unwrap();
        let made_page = fs::read_to_string(out.with_extension("html")).unwrap();
        // Compared as booleans: a difference of a 200 KB file is not worth printing.
        assert!(
            made == set,
            "{name}.json differs from the set made from the inputs; make it again as docs/examples/report-set/README.md says"
        );
        assert!(
            made_page == page,
            "{name}.html differs from the page made from the inputs; make it again as docs/examples/report-set/README.md says"
        );
    }
}

#[test]
fn the_example_holds_the_six_refactorings_and_no_name_of_the_python_project() {
    let (set, _) = expected("set");
    let set = set::read(&set).unwrap();
    let titles: Vec<_> = set.steps.iter().map(|s| s.title.as_str()).collect();
    assert_eq!(
        titles,
        [
            "Lifecycle monitors, 7 files",
            "Report envelope, 6 files",
            "Clipboard lease",
            "Batch progress",
            "SharedFrame, one type",
            "Display path, 6 files",
        ]
    );
    let counted: Vec<_> = set.projects.iter().filter(|p| p.counts_only).collect();
    assert_eq!(counted.len(), 1);
    assert_eq!(counted[0].name, None);
    // The project's name as the inputs give it, and the names the receipts were given before the
    // tool numbered them, are in no committed set or page.
    for name in ["set", "drift-rdp", "display-path"] {
        for ext in ["json", "html"] {
            let text = fs::read_to_string(example(&format!("{name}.{ext}"))).unwrap();
            for word in ["python-finance", "anonfn", "anonfile"] {
                assert!(!text.contains(word), "{word} in {name}.{ext}");
            }
        }
    }
}
