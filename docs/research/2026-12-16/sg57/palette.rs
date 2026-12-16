// Independent expected values for the published colored 3.1.1 palette.
use colored::{control, Color, Color::*, Colorize};
use std::borrow::Cow;

const COLORS: [Color; 16] = [
    Black,
    Red,
    Green,
    Yellow,
    Blue,
    Magenta,
    Cyan,
    White,
    BrightBlack,
    BrightRed,
    BrightGreen,
    BrightYellow,
    BrightBlue,
    BrightMagenta,
    BrightCyan,
    BrightWhite,
];
const RGB: [i32; 16] = [
    0x000000, 0xcd0000, 0x00cd00, 0xcdcd00, 0x0000ee, 0xcd00cd, 0x00cdcd, 0xe5e5e5, 0x7f7f7f,
    0xff0000, 0x00ff00, 0xffff00, 0x5c5cff, 0xff00ff, 0x00ffff, 0xffffff,
];

fn nearest(r: u8, g: u8, b: u8) -> usize {
    let mut best = i32::MAX;
    let mut index = 0;
    for (i, &hex) in RGB.iter().enumerate() {
        let x = i32::from(r) - (hex >> 16);
        let y = i32::from(g) - ((hex >> 8) & 255);
        let z = i32::from(b) - (hex & 255);
        let score = x * x + y * y + z * z;
        if score < best {
            best = score;
            index = i;
        }
    }
    index
}

fn check(color: Color, fg: &str, bg: &str, borrowed: bool, display: bool) {
    for (actual, expected) in [(color.to_fg_str(), fg), (color.to_bg_str(), bg)] {
        assert_eq!(actual, expected, "{color:?}");
        assert_eq!(matches!(actual, Cow::Borrowed(_)), borrowed, "{color:?}");
    }
    if display {
        let input = "α\x1b[0mβ\x1b[0m";
        let styled = input.bold().color(color).on_color(color);
        let start = format!("\x1b[1;{bg};{fg}m");
        control::set_override(true);
        assert_eq!(
            styled.to_string(),
            format!("{start}α\x1b[0m{start}β\x1b[0m{start}\x1b[0m")
        );
        control::set_override(false);
        assert_eq!(styled.to_string(), input);
        control::unset_override();
    }
}

fn observe(mode: &str, full: bool) {
    assert_eq!(
        std::env::var("COLORTERM").ok().as_deref(),
        (mode != "absent").then_some(mode)
    );
    let codes = COLORS.map(|color| {
        let i = COLORS.iter().position(|&c| c == color).unwrap();
        let fg = if i < 8 { 30 + i } else { 90 + i - 8 };
        (fg.to_string(), (fg + 10).to_string())
    });
    for (color, (fg, bg)) in COLORS.into_iter().zip(&codes) {
        check(color, fg, bg, true, true);
    }
    for i in 0..=255 {
        check(
            AnsiColor(i),
            &format!("38;5;{i}"),
            &format!("48;5;{i}"),
            false,
            true,
        );
    }
    let sample = [0, 1, 92, 102, 103, 119, 127, 128, 205, 229, 238, 254, 255];
    let all: Vec<u8> = (0..=255).collect();
    let values = if full { &all[..] } else { &sample[..] };
    let mut hits = [0u32; 16];
    for &r in values {
        for &g in values {
            for &b in values {
                let color = TrueColor { r, g, b };
                if matches!(mode, "truecolor" | "24bit") {
                    check(
                        color,
                        &format!("38;2;{r};{g};{b}"),
                        &format!("48;2;{r};{g};{b}"),
                        false,
                        true,
                    );
                } else {
                    let i = nearest(r, g, b);
                    hits[i] += 1;
                    check(color, &codes[i].0, &codes[i].1, true, !full);
                }
            }
        }
    }
    println!(
        "{mode} named=16 indexed=256 rgb={} fallback={hits:?}",
        values.len().pow(3)
    );
}

#[cfg(not(test))]
fn main() {
    let mode = std::env::args().nth(1).unwrap();
    observe(&mode, mode == "absent");
}

#[test]
fn palette() {
    if let Ok(mode) = std::env::var("SG57_MODE") {
        observe(&mode, false);
        return;
    }
    for mode in ["absent", "truecolor", "24bit", "TRUECOLOR"] {
        let mut cmd = std::process::Command::new(std::env::current_exe().unwrap());
        cmd.args(["--exact", "palette"]).env("SG57_MODE", mode);
        if mode == "absent" {
            cmd.env_remove("COLORTERM");
        } else {
            cmd.env("COLORTERM", mode);
        }
        assert!(cmd.status().unwrap().success(), "{mode}");
    }
}
