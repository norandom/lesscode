// The contract exists before publication. Verify a parent from Git on its own merits.
impl Plan {
    fn check_parent(&self, commit: &str) -> Check<()> {
        let parents = git(&["show", "-s", "--format=%P", commit])?;
        let expected = format!("{}\n", self.candidate);
        if parents == expected.as_bytes() {
            return Ok(());
        }
        let parent = std::str::from_utf8(&parents)?.trim();
        require(
            parent.len() == 40 && parent.bytes().all(|b| b.is_ascii_hexdigit()),
            "parent",
        )?;
        require(
            git(&["show", "-s", "--format=%P", parent])? == expected.as_bytes(),
            "parent",
        )?;
        let (bundle, row) = self.committed(parent)?;
        let verdict = verified(&bundle, &self.pins)?;
        self.check_line(&row, &verdict, &self.pins)
    }
}
