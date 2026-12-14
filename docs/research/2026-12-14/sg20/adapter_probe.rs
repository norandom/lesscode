    // Research transport only. Each history gets a fresh Authoring and Metered.
    #[test]
    #[ignore = "SG20 scripted local experiment"]
    fn sg20_replay() {
        use std::io::{BufRead, BufReader, Write};
        use std::os::unix::net::UnixListener;
        let socket = std::env::var("SG20_SOCKET").unwrap();
        let listener = UnixListener::bind(socket).unwrap();
        for connection in listener.incoming() {
            let mut connection = connection.unwrap();
            let mut input = BufReader::new(connection.try_clone().unwrap());
            let mut line = String::new();
            while input.read_line(&mut line).unwrap() > 0 {
                let word = line.trim();
                if word == "end" { return; }
                let events: Vec<u8> = word.bytes().map(|b| b - b'0').collect();
                assert!([3, 7].contains(&events.len()) && events.iter().all(|e| *e < 5));
                let record = through_the_adapter(&json!({"replies": events}));
                writeln!(connection, "{}", record).unwrap();
                line.clear();
            }
        }
    }
