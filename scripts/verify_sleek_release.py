import hashlib
import re
import sys
from pathlib import Path

VERSION = r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"
RELEASE_ROOT = "https://github.com/hubtwork/Sleek/releases/download"
TARGETS = (
    "aarch64-apple-darwin",
    "x86_64-apple-darwin",
    "aarch64-unknown-linux-gnu",
    "x86_64-unknown-linux-gnu",
)


def candidate_version(formula):
    matches = re.findall(r'^  version "(' + VERSION + r')"$', formula.decode(), re.M)
    if len(matches) != 1:
        raise ValueError("expected exactly one canonical Sleek version")
    return matches[0]


def verify(candidate, release_formula, sums):
    version = candidate_version(candidate)
    if candidate != release_formula:
        raise ValueError("candidate formula differs from the published release asset")
    digests = {}
    for line in sums.splitlines():
        entry = re.fullmatch(r"([a-f0-9]{64})  ([A-Za-z0-9_.-]+)", line)
        if not entry or entry[2] in digests:
            raise ValueError("invalid or duplicate entry in SHA256SUMS")
        digests[entry[2]] = entry[1]
    if digests.get("sleek.rb") != hashlib.sha256(release_formula).hexdigest():
        raise ValueError("published formula checksum does not match")
    root = f"{RELEASE_ROOT}/v{version}/"
    expected = {f"sleek-v{version}-{target}.tar.gz" for target in TARGETS}
    pairs = re.findall(r'^\s+url "([^"\n]+)"\n\s+sha256 "([a-f0-9]{64})"$',
                       candidate.decode(), re.M)
    if len(pairs) != len(expected):
        raise ValueError("candidate must declare one checked URL for each supported target")
    for url, checksum in pairs:
        if not url.startswith(root):
            raise ValueError("formula references an unexpected release")
        name = url.removeprefix(root)
        if name not in expected or digests.get(name) != checksum:
            raise ValueError(f"unexpected asset or mismatched checksum: {name}")
        expected.remove(name)
    return version


def main():
    try:
        formula = Path(sys.argv[2]).read_bytes()
        if sys.argv[1] == "version" and len(sys.argv) == 3:
            print(candidate_version(formula))
        elif sys.argv[1] == "verify" and len(sys.argv) == 5:
            print(verify(formula, Path(sys.argv[3]).read_bytes(), Path(sys.argv[4]).read_text()))
        else:
            raise ValueError("use version FORMULA or verify FORMULA RELEASE_FORMULA SHA256SUMS")
    except (IndexError, OSError, ValueError) as error:
        print(f"Sleek tap verification failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
