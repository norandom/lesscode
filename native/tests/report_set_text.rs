//! The page written with a report set inside (`.kiro/specs/report-set`,
//! task 6.1). The page is looked at as text; no browser is started here.

use lesscode_core::dashboard::log::RunLog;
use lesscode_core::dashboard::set::{self, Note, ReportSet};
use lesscode_core::dashboard::text;

/// The fixed set of six steps the page's checks show.
fn six() -> ReportSet {
    set::read(include_str!("../page/set-six.json")).unwrap()
}

/// Markup and the end of a script, in a note of the set and in a note of a
/// step.
const MARKUP: &str = "<b>bold</b></script><script>alert(1)</script><!-- left open";

fn with_markup() -> ReportSet {
    let mut set = six();
    let note = |text: &str| Note {
        text: text.to_owned(),
        by: Some("</script>".to_owned()),
    };
    set.notes.push(note(MARKUP));
    set.steps[0]
        .notes
        .push(note(&format!("before {MARKUP} after")));
    set
}

#[test]
fn a_set_with_markup_is_written_and_read_back_unchanged() {
    let written = with_markup();
    let page = text::set(&written).unwrap();
    assert_eq!(text::set_of(&page).unwrap(), written);
    // The note cannot end the script: no `<` of the set stands in the page.
    assert!(!page.contains("alert(1)</script>"));
    assert!(!page.contains("<b>bold"));
    let run = text::report(&RunLog::new("step plan", "2.1.0", &[], 0).snapshot()).unwrap();
    assert_eq!(
        page.matches("</script>").count(),
        run.matches("</script>").count()
    );
    assert_eq!(
        page.matches("<script>").count(),
        run.matches("<script>").count()
    );
}

#[test]
fn the_same_set_gives_the_same_page() {
    assert_eq!(
        text::set(&with_markup()).unwrap(),
        text::set(&with_markup()).unwrap()
    );
}

#[test]
fn a_set_page_holds_no_run_and_a_run_page_no_set() {
    let page = text::set(&six()).unwrap();
    // The two places of a run stay empty, as the place of a set does in a run's page.
    assert!(page.contains("const events = /*EVENTS*/null;\nconst data = /*DATA*/null;\n"));
    assert!(!page.contains("/*SET*/"));

    let snapshot = RunLog::new("step plan", "2.1.0", &[], 0).snapshot();
    let run = text::report(&snapshot).unwrap();
    assert!(run.contains("const set = /*SET*/null;\n"));
    let refused = text::set_of(&run).unwrap_err();
    assert!(refused.contains("without a set"), "{refused}");
}

#[test]
fn a_changed_set_inside_a_page_is_refused_by_the_reader() {
    let page = text::set(&six()).unwrap();
    let kind = "\"kind\":\"lesscode report set\"";
    assert_eq!(page.matches(kind).count(), 1);
    let changed = page.replacen(kind, "\"kind\":\"another kind\"", 1);
    let refused = text::set_of(&changed).unwrap_err();
    assert!(refused.starts_with("kind:"), "{refused}");
}
