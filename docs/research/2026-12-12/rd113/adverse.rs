// Build beside rd113.rs as a separate example.
mod probe {
    include!("rd113.rs");

    pub fn challenge() {
        for case in ["inner_import", "later_definition", "parent_attribute"] {
            let mut files = Files::new();
            let mut init = "from .utils import f as f\n".to_string();
            let mut caller = "import pkg as p\ndef run():\n    p.f()\n";
            match case {
                "inner_import" => {
                    caller = "import pkg as p\ndef run():\n    import other as p\n    p.f()\n";
                }
                "later_definition" => init.push_str("def f(): return 2\n"),
                "parent_attribute" => {
                    init = "import other as utils\n".into();
                    caller = "from pkg import utils as p\ndef run():\n    p.f()\n";
                }
                _ => unreachable!(),
            }
            add(&mut files, "caller.py", caller.into());
            add(&mut files, "pkg/__init__.py", init);
            add(&mut files, "pkg/utils.py", "def f(): return 1\n".into());
            add(&mut files, "other.py", "def f(): return 3\n".into());
            let result = link(&files, "caller.py", caller.lines().count(), "p.f");
            println!("{}", json!([case, result]));
        }
    }
}

fn main() {
    probe::challenge();
}
