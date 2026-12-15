//! Frozen trial-counts-v1 order. Walk the bounded sequence without allocating
//! first, including its identity check against the unique R289 corpus.
use super::Failure;
use serde::Serialize;
use sha2::{Digest, Sha256};

const TRIALS: [u32; 8] = [0, 1, 2, 3, 4, 5, 6, 20];
const HIGH: [u32; 2] = [u32::MAX, u32::MAX - 3];
const MAX_CALLS: u32 = 6;
pub(super) const TOTAL: usize = 4109;
// R289 reviewed/out/missed/inputs.json, one byte of arity followed by
// that many little-endian u32s per row. This also pins the input indices.
const ORDER: [u8; 32] = [
    0x6f, 0xc2, 0x70, 0x37, 0x14, 0xd3, 0x45, 0xc2, 0x93, 0x62, 0x85, 0x7a, 0xa8, 0x22, 0xbe, 0x9c,
    0x9c, 0x7b, 0xd0, 0x31, 0xb9, 0x03, 0x61, 0xc2, 0xe6, 0xc6, 0x40, 0xac, 0x4d, 0xf3, 0x8f, 0x9d,
];

#[derive(Debug, Copy, Clone, PartialEq, Eq, Serialize)]
pub enum Case {
    /// Initial trials, not run, first passed, passed and quick mode.
    Counts([u32; 5]),
    /// Scheduled calls and immediate failures, least significant bit first.
    Script {
        word: [u32; 2],
        initial_requests: u32,
    },
}

impl Case {
    pub fn input(&self) -> &[u32] {
        match self {
            Self::Counts(word) => word,
            Self::Script { word, .. } => word,
        }
    }

    pub(super) fn consumed(&self, stop: Option<usize>) -> Result<Option<[u32; 2]>, Failure> {
        match (*self, stop) {
            (Self::Counts(_), None) => Ok(None),
            (
                Self::Script {
                    word: [n, bits],
                    initial_requests: 0,
                },
                Some(used),
            ) if n <= MAX_CALLS && used <= n as usize && bits < (1 << n) => {
                Ok(Some([used as u32, bits & ((1 << used) - 1)]))
            }
            _ => Err(Failure::Input(format!(
                "unsupported trace {self:?}, stop {stop:?}"
            ))),
        }
    }
}

// For t trials there are C(t+3,3) ways to divide them among missing,
// rejected, first-pass and repaired, times two modes. Bound the operands
// before evaluating the formula, iterating the ranges or shifting a mask.
fn bounded(trials: &[u32; 8], calls: u32) -> bool {
    if calls > 6 || trials.iter().any(|&t| t > 20) {
        return false;
    }
    let counts: u32 = trials.iter().map(|t| (t + 1) * (t + 2) * (t + 3) / 3).sum();
    let scripts = (1_u32 << (calls + 1)) - 1;
    let high = HIGH.len() * 5 * 2;
    (counts, high, scripts) == (3962, 20, 127) && counts as usize + high + scripts as usize == TOTAL
}

fn counts(t: u32) -> impl Iterator<Item = Case> + Clone {
    (0..=t).flat_map(move |n| {
        (0..=t - n).flat_map(move |p| {
            (0..=p).flat_map(move |f| [0, 1].map(|q| Case::Counts([t, n, f, p, q])))
        })
    })
}

fn high(t: u32) -> impl Iterator<Item = Case> + Clone {
    // Division precedes multiplication even at u32::MAX.
    [0, t / 2, t / 4 * 3, t - 1, t]
        .into_iter()
        .flat_map(move |p| [Case::Counts([t, 0, p, p, 0]), Case::Counts([t, 0, 0, p, 1])])
}

fn scripts(t: u32) -> impl Iterator<Item = Case> + Clone {
    (0..1 << t).map(move |mask| Case::Script {
        word: [t, mask],
        initial_requests: 0,
    })
}

fn validate(cases: impl Iterator<Item = Case>) -> Result<(), Failure> {
    let mut hash = Sha256::new();
    let mut len = 0;
    for case in cases.take(TOTAL + 1) {
        if matches!(case, Case::Script { .. }) {
            case.consumed(Some(0))?;
        }
        let word = case.input();
        hash.update([word.len() as u8]);
        for x in word {
            hash.update(x.to_le_bytes());
        }
        len += 1;
    }
    if len != TOTAL || hash.finalize()[..] != ORDER {
        return Err(Failure::Input(format!(
            "expected the unique ordered domain, got {len} cases"
        )));
    }
    Ok(())
}

pub fn reviewed_cases() -> Result<Vec<Case>, Failure> {
    if !bounded(&TRIALS, MAX_CALLS) {
        return Err(Failure::Input("unsupported trial bounds".into()));
    }
    let cases = TRIALS
        .into_iter()
        .flat_map(counts)
        .chain(HIGH.into_iter().flat_map(high))
        .chain((0..=MAX_CALLS).flat_map(scripts));
    validate(cases.clone())?;
    let mut result = Vec::with_capacity(TOTAL);
    result.extend(cases);
    Ok(result)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn preflight_refuses_unbounded_counts_and_histories() {
        assert!(!bounded(&[u32::MAX; 8], 6));
        for n in [5, 7, 32, u32::MAX] {
            assert!(!bounded(&TRIALS, n));
        }
        for word in [[7, 0], [32, 0], [u32::MAX, 1], [6, 64], [0, 1]] {
            let case = Case::Script {
                word,
                initial_requests: 0,
            };
            assert!(case.consumed(Some(0)).is_err());
        }
        let shifted = Case::Script {
            word: [2, 3],
            initial_requests: 1,
        };
        assert!(shifted.consumed(Some(1)).is_err());
        let case = Case::Script {
            word: [6, 61],
            initial_requests: 0,
        };
        assert_eq!(case.consumed(Some(2)).unwrap(), Some([2, 1]));
        assert!(case.consumed(Some(7)).is_err());
        assert!(case.consumed(None).is_err());
        assert!(Case::Counts([0; 5]).consumed(Some(0)).is_err());
    }

    #[test]
    fn domain_refuses_truncation_duplicate_and_reordering() {
        let mut cases = reviewed_cases().unwrap();
        assert!(validate(cases.iter().copied().take(TOTAL - 1)).is_err());
        cases.swap(0, 1);
        assert!(validate(cases.iter().copied()).is_err());
        cases[1] = cases[0];
        assert!(validate(cases.into_iter()).is_err());
    }
}
