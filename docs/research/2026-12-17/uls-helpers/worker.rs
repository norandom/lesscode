
fn known_worker(worker:&Value)->bool {
    let c:Value=serde_json::from_str(include_str!("../contracts.json")).unwrap();
    let names=["stream","encoding","stream-test"];
    let Some(rows)=worker["artifacts"].as_object() else {return false;};
    rows.len()==3 && worker["adapter"]==c["providers"]["criterion.py"] && names.iter().all(|role| {
        let rule=&c["templates"][*role][0];
        let Some(path)=rule["path"].as_str() else {return false;};
        let Some(row)=rows.get(path) else {return false;};
        row["role"]==*role && row["provider"]["file"]=="native_events.py"
            && row["provider"]["sha256"]==c["providers"]["native_events.py"]
            && row["provider"]["contract"]==sha256_hex_bytes(include_bytes!("../contracts.json"))
    })
}
