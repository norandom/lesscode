    if let Some(ref required) = obligation {
        use crate::adapters::driver::run_command::preview;
        let provider = (!required["effects"].is_null()
            && required["pairs"].as_array().unwrap().iter().all(|p| p["coverage"] == "covered"))
            .then_some(&required["adapter"]);
        let selection_us = started.elapsed().as_micros();
        let tool = Preflight::check(&args, required);
        let reviewed = preview(&config, pack)?;
        let mut decision = json!({"provider":provider, "selection_us":selection_us,
                                   "preflight":tool, "reviewed":reviewed});
        if let Some(path) = std::env::var_os("ORDINARY") {
            let other = RunConfig::read(&PathBuf::from(path))?;
            assert_eq!(config.files, other.files);
            assert_eq!(config.language, other.language);
            let mut same = config;
            same.functions = other.functions;
            let ordinary = preview(&same, pack)?;
            for file in &same.files {
                let left = &reviewed["files"][file];
                let right = &ordinary["files"][file];
                let ids = |f: &Value| f["jobs"].as_array().unwrap().iter().map(|j|
                    json!([j["site"],j["operator"],j["sha256"]])).collect::<Vec<_>>();
                decision["same_scope"][file] = json!(left["sites"] == right["sites"]
                    && ids(left) == ids(right));
            }
            decision["ordinary"] = ordinary;
        }
        decision["elapsed_us"] = json!(started.elapsed().as_micros());
        emit_json(&decision, Some(&args.out))?;
        return Ok(0);
    }
