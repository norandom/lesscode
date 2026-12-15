// Plan-driven research verifier. The expected contract digest comes from the invoker.
include!("shared.rs");
use serde::Deserialize;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Plan {
    pins: Value,
    base: String,
    candidate: String,
    declaration: String,
    source: Option<String>,
    directory: String,
    ledger: String,
    files: Vec<String>,
    format: Format,
}

#[derive(Deserialize)]
enum Format {
    Native,
    EvidenceOnly,
}

fn relative(path: &str) -> bool {
    path.split('/')
        .all(|part| !matches!(part, "" | "." | ".." | ".git"))
}

fn contract() -> Check<Plan> {
    let bytes = fs::read(std::env::var("CONTRACT")?)?;
    require(
        digest(&bytes)? == std::env::var("CONTRACT_SHA")?,
        "contract",
    )?;
    let plan: Plan = serde_json::from_slice(&bytes)?;
    for path in [&plan.declaration, &plan.directory, &plan.ledger] {
        require(relative(path), "path")?;
    }
    let names = plan.names();
    require(
        names.len() == plan.files.len() + 1 && names.contains("verdict.json"),
        "inventory",
    )?;
    for name in names {
        require(relative(name) && !name.contains('/'), "filename")?;
    }
    Ok(plan)
}

impl Plan {
    fn names(&self) -> BTreeSet<&str> {
        self.files
            .iter()
            .map(String::as_str)
            .chain(["manifest.json"])
            .collect()
    }

    fn path(&self, name: &str) -> String {
        format!("{}/{name}", self.directory)
    }

    fn identities(&self) -> Check<()> {
        require(self.base == revision("main")?, "base")?;
        for (field, id) in [("base", &self.base), ("revision", &self.candidate)] {
            let value = match &self.source {
                None => id.clone(),
                Some(path) => digest(&git(&["show", &format!("{id}:{path}")])?)?,
            };
            require(value == self.pins[field], "source")?;
        }
        let path = format!("{}:{}", self.candidate, self.declaration);
        require(
            digest(&git(&["show", &path])?)? == self.pins["declaration"],
            "declaration",
        )?;
        let inputs = tree(&self.candidate)?;
        require(!inputs.contains_key(&self.ledger), "ledger predecessor")?;
        for name in self.names() {
            let output = self.path(name);
            require(
                output != self.ledger && !inputs.contains_key(&output),
                "overlap",
            )?;
        }
        Ok(())
    }

    fn selection(&self, args: &[String]) -> Check<Value> {
        let path = Path::new(&args[2]);
        require(path.is_file(), "no selection")?;
        let state: Value = serde_json::from_slice(&fs::read(path)?)?;
        require(
            state["manifest"].is_string() && state["verdict"].is_string(),
            "incomplete check",
        )?;
        require(state["plan"] == digest(&fs::read(&args[3])?)?, "plan")?;
        for field in ["base", "revision", "plan", "declaration"] {
            require(state[field] == self.pins[field], "selection inputs")?;
        }
        self.identities()?;
        Ok(state)
    }

    fn working(&self) -> Check<Bundle> {
        let mut files = Bundle::new();
        for item in fs::read_dir(&self.directory)? {
            let file = item?;
            let name = file.file_name().into_string().map_err(|_| "name")?;
            if self.path(&name) != self.declaration {
                files.insert(name, regular(&file.path())?);
            }
        }
        require(
            files.keys().map(String::as_str).collect::<BTreeSet<_>>() == self.names(),
            "inventory",
        )?;
        Ok(files)
    }

    fn committed(&self, commit: &str) -> Check<(Bundle, Vec<u8>)> {
        let parents = git(&["show", "-s", "--format=%P", commit])?;
        require(
            parents == format!("{}\n", self.candidate).as_bytes(),
            "parent",
        )?;
        let before = tree(&self.candidate)?;
        let after = tree(commit)?;
        let added: BTreeSet<_> = after
            .keys()
            .filter(|p| !before.contains_key(*p))
            .cloned()
            .collect();
        let mut allowed: BTreeSet<_> = self.names().iter().map(|name| self.path(name)).collect();
        allowed.insert(self.ledger.clone());
        require(added == allowed, "committed outputs")?;
        require(
            before.iter().all(|(k, v)| after.get(k) == Some(v)),
            "changed input",
        )?;
        let read = |name: &str| -> Check<Vec<u8>> {
            let oid = after[name]
                .strip_prefix("100644 blob ")
                .ok_or("committed mode")?;
            git(&["cat-file", "blob", oid])
        };
        let mut files = Bundle::new();
        for name in self.names() {
            files.insert(name.to_owned(), read(&self.path(name))?);
        }
        Ok((files, read(&self.ledger)?))
    }

    fn expected(&self, verdict: &Value, state: &Value, date: &str) -> Check<Vec<u8>> {
        civil_date(date).ok_or("ledger format")?;
        match self.format {
            Format::Native => entry(verdict, state, date),
            Format::EvidenceOnly => line(&json!({"kind":"evidence-only","date":date,
                "previous":"","selection":state})),
        }
    }

    fn check_line(&self, bytes: &[u8], verdict: &Value, state: &Value) -> Check<()> {
        let row: Value = serde_json::from_slice(bytes).map_err(|_| "ledger format")?;
        let date = row["date"].as_str().ok_or("ledger format")?;
        require(
            bytes == self.expected(verdict, state, date)?,
            "ledger content",
        )
    }

    fn record(&self, state: &Value, args: &[String]) -> Check<&'static str> {
        require(self.candidate == revision("HEAD")?, "candidate")?;
        let verdict = verified(&self.working()?, state)?;
        let path = Path::new(&self.ledger);
        if path.try_exists()? {
            self.check_line(&regular(path)?, &verdict, state)?;
            return Ok("unchanged");
        }
        let row = self.expected(&verdict, state, &args[4])?;
        fs::create_dir_all(path.parent().ok_or("ledger path")?)?;
        require(self.candidate == revision("HEAD")?, "candidate")?;
        require(contract()?.selection(args)? == *state, "superseded")?;
        fs::File::create_new(path)?.write_all(&row)?;
        Ok("appended")
    }
}

fn run(args: &[String]) -> Check<&'static str> {
    require(args.len() >= 5, "usage")?;
    let plan = contract()?;
    let state = plan.selection(args)?;
    if args[1] == "record" {
        return plan.record(&state, args);
    }
    require(args[1] == "guard" && args.len() == 6, "usage")?;
    let (bundle, ledger) = plan.committed(&revision(&args[5])?)?;
    let verdict = verified(&bundle, &state)?;
    plan.check_line(&ledger, &verdict, &state)?;
    Ok("accepted")
}
