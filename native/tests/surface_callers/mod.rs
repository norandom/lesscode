use super::{derive, fs, get, items, scratch, str_of, surface, tree, J, MOD, SCOPE};

#[test]
fn imported_names_retain_decorated_and_reexported_kinds() {
    let root = scratch("export-kinds");
    fs::write(
        root.join(SCOPE[0]),
        "from origin import original as exposed\n@wrap\ndef decorated(): pass\n",
    )
    .unwrap();
    fs::write(
        root.join("src/client.py"),
        "from pkg.mod import exposed as local, decorated\n",
    )
    .unwrap();
    let report = derive(&root, &SCOPE, &[]);
    let names = get(get(get(&report, "modules"), MOD), "names");
    assert_eq!(
        str_of(get(get(names, "exposed"), "kind")),
        "reexport:origin"
    );
    assert_eq!(str_of(get(get(names, "decorated"), "kind")), "function");
    fs::remove_dir_all(root).unwrap();
}

#[test]
fn recorder_paths_are_sorted_and_unique() {
    let root = tree("recorder-order");
    fs::write(root.join("tools/another.py"), "").unwrap();
    let first = "tools/another.py";
    let last = "tools/recorder.py";
    let report = derive(&root, &SCOPE, &[last, first, last]);
    assert_eq!(
        items(get(&report, "recorder_files")),
        &[J::str(first), J::str(last)]
    );
    fs::remove_dir_all(root).unwrap();
}

#[test]
fn missing_scope_source_returns_its_path() {
    let root = scratch("missing-scope");
    let err = surface::derive_surface(&root, &[SCOPE[0].into()], &[], &[]).unwrap_err();
    assert!(err.0.contains(&root.join(SCOPE[0]).display().to_string()));
    fs::remove_dir_all(root).unwrap();
}

#[test]
fn invalid_importer_returns_its_path() {
    let root = scratch("invalid-importer");
    let path = root.join("src/client.py");
    fs::write(&path, [0xff]).unwrap();
    let err = surface::derive_surface(&root, &[], &[], &[]).unwrap_err();
    assert!(err
        .0
        .starts_with(&format!("invalid UTF-8 in {}", path.display())));
    fs::remove_dir_all(root).unwrap();
}

#[cfg(unix)]
#[test]
fn unreadable_scan_directory_returns_its_path() {
    use std::os::unix::fs::PermissionsExt;
    let root = scratch("unreadable");
    let path = root.join("src/pkg");
    let original = fs::metadata(&path).unwrap().permissions();
    fs::set_permissions(&path, fs::Permissions::from_mode(0o000)).unwrap();
    // Privileged runners can still list a mode-zero directory.
    if fs::read_dir(&path).is_err() {
        let err = surface::derive_surface(&root, &[], &[], &[]).unwrap_err();
        assert!(err.0.contains(&path.display().to_string()));
    }
    fs::set_permissions(path, original).unwrap();
    fs::remove_dir_all(root).unwrap();
}
