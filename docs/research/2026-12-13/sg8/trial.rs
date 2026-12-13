use serde_json::Value;
fn probe(lang: &str, path: &str) -> Result<()> {
    let text = fs::read_to_string(path)?;
    let ast = tree::parse(&text, tree::grammar(lang)?)?;
    let root = ast.root();
    let nodes = tree::walk(&root);
    let count = |kind: &str| nodes.iter().filter(|x| x.kind() == kind).count();
    println!(
        "{}",
        json!({"language":lang,"source":path,"sha256":sha256_hex(text.as_bytes()),"first_error":tree::first_error(&root),"definitions":count("function_definition"),"calls":count("call_expression")})
    );
    Ok(())
}
fn probes() -> Result<()> {
    probe("c", "adler32.c")?;
    probe("cpp", "filepath.cc")?;
    probe("c", "c.body")?;
    probe("cpp", "cpp.body")
}
const ARMS: [&str; 3] = ["base", "clean", "changed"];
fn expression(g: &str, n: usize) -> String {
    let mut s = "h".to_owned();
    for i in (0..n).rev() {
        s=format!("(let ((e e{i})(deny {g}))
 (let ((fetch (and (not pending) (< r 2) (or (and (= e 0) (not closed)) (and (= e 2) (not deny))))))
 (let ((nr (+ r (ite fetch 1 0))) (available (or pending fetch)))
 (let ((ret (ite (= e 1) 2 (ite (= e 0) (ite (and (not closed) available) 1 0) (ite (or deny (not available)) 5 (+ 2 nr))))))
 (let ((r nr)(h (+ (* h 32) (* ret 4) nr))(closed (or closed (= e 1)))
 (pending (ite (= e 0) available (and pending (or (= e 1) deny))))) {s})))))");
    }
    format!("(let ((closed false)(pending false)(r 0)(h 0)) {s})")
}
fn read_json(p: &str) -> Result<Value> {
    Ok(serde_json::from_slice(&fs::read(p)?)?)
}
fn generate() -> Result<()> {
    probes()?;
    let mut guards = vec![];
    let mut files = vec![
        "io.jar".to_string(),
        "target/debug/sg8".into(),
        "jdk/bin/java".into(),
    ];
    for a in ARMS {
        let file = format!("{a}/java/org/apache/commons/csv/CSVParser.java");
        let guard = guard_trial::lower(Path::new(&file))?;
        println!("{guard}");
        guards.push(guard);
        files.push(file);
        let mut dirs = vec![Path::new(a).join("classes")];
        while let Some(dir) = dirs.pop() {
            for e in fs::read_dir(dir)? {
                let p = e?.path();
                if p.is_dir() {
                    dirs.push(p)
                } else {
                    files.push(p.display().to_string())
                }
            }
        }
    }
    let changed = fs::read_to_string(&files[3])?;
    for bad in [
        changed.replace(
            "public CSVRecord next() {\n            if (isClosed())",
            "public CSVRecord next() {\n            if (isClosed() || current == null)",
        ),
        format!("{changed}\n// drift"),
    ] {
        fs::write("bad.java", bad)?;
        println!(
            "refused {}",
            guard_trial::lower(Path::new("bad.java")).unwrap_err()
        );
    }
    files.sort();
    let pins = files
        .iter()
        .map(|p| json!({"path":format!("/trial/{p}"),"sha256":sha256_hex(&fs::read(p).unwrap())}))
        .collect::<Vec<_>>();
    let rust = read_json("rust.json")?;
    for n in 0..=4usize {
        let arms=ARMS.iter().zip(&guards).map(|(a,g)|json!({"label":a,"command":["/trial/target/debug/sg8","run",a,"{inputs}","{output}"],"expression":expression(g["predicate"].as_str().unwrap(),n)})).collect::<Vec<_>>();
        let symbols = (0..n.max(1))
            .map(|i| json!({"name":format!("e{i}"),"min":0,"max":if n==0{0}else{2}}))
            .collect::<Vec<_>>();
        let events = (0..n).map(|i| format!("{{e{i}}}")).collect::<Vec<_>>();
        fs::write(
            format!("n{n}.json"),
            serde_json::to_vec(
                &json!({"solver":rust["solver"],"symbols":symbols,"sort":"Int","case":{"id":"{id}","events":events},"pins":pins,"arms":arms,"compare":[["base","clean"],["base","changed"]]}),
            )?,
        )?;
    }
    Ok(())
}
fn replay(a: &str, input: &str, output: &str) -> Result<()> {
    let cases = read_json(input)?;
    let cases = cases.as_array().unwrap();
    let events = |c: &Value| {
        c["events"]
            .as_array()
            .unwrap()
            .iter()
            .map(|v| ["hasNext", "close", "next"][v.as_u64().unwrap() as usize])
            .collect::<Vec<_>>()
    };
    let mut cmd = std::process::Command::new("/trial/jdk/bin/java");
    cmd.args([
        "-cp",
        &format!("/trial/{a}/classes:/trial/io.jar"),
        "GuardReplay",
    ]);
    if cases.len() == 1 {
        cmd.arg("witness").args(events(&cases[0]));
    } else {
        cmd.arg("all");
    }
    let j = cmd.output()?;
    assert!(j.status.success(), "{:?}", j);
    let text = String::from_utf8(j.stdout)?;
    let mut reports = vec![];
    for c in cases {
        let es = events(c);
        let key = if es.is_empty() {
            "root".into()
        } else {
            es.join(",")
        };
        let rows = text
            .lines()
            .filter_map(|line| line.strip_prefix(&format!("{key}\t")))
            .collect::<Vec<_>>();
        assert_eq!(rows.len(), 1 + es.len());
        assert_eq!(rows[0], "start\tstart\t0");
        let mut value = 0;
        for (e, row) in es.iter().zip(&rows[1..]) {
            let fields = row.split('\t').collect::<Vec<_>>();
            assert_eq!(fields[0], *e);
            let k = [
                "false",
                "true",
                "closed",
                "oak",
                "elm",
                "throws:NoSuchElementException",
            ]
            .iter()
            .position(|v| *v == fields[1])
            .unwrap();
            let r = fields[2].parse::<usize>()?;
            assert!(r <= 2);
            value = 32 * value + 4 * k + r;
        }
        reports.push(json!({"id":c["id"],"value":value,"trace":rows,"word":key}));
    }
    fs::write(output, serde_json::to_vec(&json!({"reports":reports}))?)?;
    Ok(())
}
fn main() -> Result<()> {
    let args = env::args().collect::<Vec<_>>();
    if args.len() == 1 {
        generate()
    } else {
        replay(&args[2], &args[3], &args[4])
    }
}
