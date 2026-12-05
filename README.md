# homebrew-tap
Homebrew formulae for Sleek releases.

## Sleek candidate checks

The `Sleek tap gate` workflow checks the candidate formula bytes and all four
Homebrew archive digest declarations against the published Sleek release. It
installs and tests the candidate in an isolated tap on Apple Silicon macOS,
Intel macOS, and x86-64 Linux before allowing a successful gate. Linux arm64
has contract coverage here, not a native Homebrew install check.

Before enabling formula PR auto-merge, protect `main` against direct pushes
and force pushes and require the **Sleek tap gate** status check. Auto-merge,
if enabled, must only apply to the same-repository, formula-only release PR
for the expected version and checked revision, without bypassing protections.
This workflow does not publish, merge, or change the formula.
