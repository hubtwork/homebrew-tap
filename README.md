# homebrew-tap
Homebrew formulae for Sleek releases.

## Sleek candidate checks

The `Sleek tap gate` workflow checks the candidate formula bytes and all four
Homebrew archive digest declarations against the published Sleek release. It
installs and tests the candidate in an isolated tap on Apple Silicon macOS,
Intel macOS, and x86-64 Linux before allowing a successful gate. Linux arm64
has contract coverage here, not a native Homebrew install check.

Before enabling automated formula promotion, protect `main` against direct pushes
and force pushes and require the **Sleek tap gate** status check. Automated promotion
must only apply to the same-repository, formula-only release PR
for the expected version and checked revision, without bypassing protections.
This workflow does not publish, merge, or change the formula.

## Optional formula promotion

The trusted default-branch workflow starts disabled. To enable only after an
approved rehearsal, set the tap repository variable `SLEEK_TAP_AUTO_PROMOTE` to
`true` while retaining strict protection and the required GitHub Actions
`Sleek tap gate` check on `main`. Sleek's release workflow only opens the
formula-only, same-repository PR. Tap promotion verifies the completed candidate
workflow, exact open PR revision, latest stable release and published formula
again, then requests a normal squash of the checked SHA. It does not bypass
branch protection, turn on GitHub's general auto-merge setting, or run scripts
or artifacts from the candidate branch.

The post-promotion job installs the formula by its public tap name; it runs
in the same workflow because a merge using `GITHUB_TOKEN` does not ordinarily
trigger a new push workflow. If a public smoke fails, keep the evidence and
fix or revert with a reviewed tap PR; this workflow does not roll back or
overwrite a release automatically.
