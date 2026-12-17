# Covered Rust timing · 2026-12-17

The covered Rust command also exited zero and hit the same cost
assertion at 5.725 seconds. Neither selection was repeated. Use
[the audit patch](split.patch) in scratch to check every original
control before applying the same cost assertion. Record its failure
separately. Require both known cost failures, preserve the 30 and
120 second execution limits and keep the aggregate decision negative.
Only the missing solver and crossing commands remain unrun. This
changes the order of accounting, not the native probe or acceptance
target. The frozen originals remain in this directory.

The first audit patch omitted the start and end arguments to the
summary printer. Restored them before either remaining command.
