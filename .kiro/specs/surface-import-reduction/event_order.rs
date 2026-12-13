#[test]
fn import_event_order_before_aggregation() {
    let modules = BTreeSet::from(["pkg.alpha".to_owned(), "pkg.beta".to_owned()]);
    let source = "def nested():\n    import pkg.beta as x\n\
                  import pkg.beta as x, unrelated, pkg.alpha as x\n\
                  from pkg.alpha import VALUE as local\n";
    let (events, aliases) = scan_imports(source, &modules);
    assert!(matches!(
        events.as_slice(),
        [ScanEvent::ModuleMarker(first), ScanEvent::ModuleMarker(second),
         ScanEvent::Import(module, name), ScanEvent::ModuleMarker(last)]
         if first == "pkg.beta" && second == "pkg.alpha"
            && module == "pkg.alpha" && name == "VALUE" && last == "pkg.beta"
    ));
    assert_eq!(aliases, [("x".to_owned(), "pkg.beta".to_owned())]);
}
