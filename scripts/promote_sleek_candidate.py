import base64
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.request import urlopen

from verify_sleek_release import RELEASE_ROOT, VERSION, candidate_version, verify

TAP = "hubtwork/homebrew-tap"
RELEASE_REPO = "hubtwork/Sleek"
CANDIDATE = ".github/workflows/sleek-candidate.yml"
FORMULA = "Formula/sleek.rb"
GATE = "Sleek tap gate"
ACTIONS_APP_ID = 15368
BRANCH = re.compile(r"release/sleek-v(" + VERSION + r")\Z")
SHA = re.compile(r"[a-f0-9]{40}\Z")


class Ineligible(ValueError):
    pass


def check(condition, reason):
    if not condition:
        raise Ineligible(reason)


def api(path, *arguments):
    return json.loads(subprocess.check_output(
        ["gh", "api", path, *arguments], text=True, timeout=45,
    ))


def tap(path, *arguments):
    return api(f"repos/{TAP}/{path}", *arguments)


def repo(payload):
    return (payload or {}).get("full_name")


def release_version(run, workflow_id):
    check(run["event"] == "pull_request" and run["status"] == "completed"
          and run["conclusion"] == "success", "candidate run did not successfully complete")
    check(run["workflow_id"] == workflow_id and run["path"] == CANDIDATE,
          "candidate workflow identity changed")
    check(repo(run["repository"]) == TAP and repo(run["head_repository"]) == TAP,
          "candidate did not originate in the tap repository")
    branch = BRANCH.fullmatch(run["head_branch"] or "")
    check(branch is not None and SHA.fullmatch(run["head_sha"] or ""), "not a release branch and SHA")
    return branch[1]


def check_pull(run, pull, changed, version):
    head, base = pull["head"], pull["base"]
    check(pull["state"] == "open" and not pull["draft"] and not pull["merged"],
          "candidate PR is not open and ready")
    check(repo(head["repo"]) == TAP and repo(base["repo"]) == TAP and
          base["ref"] == "main" and head["ref"] == run["head_branch"] and
          head["sha"] == run["head_sha"], "candidate PR ref or SHA does not match the run")
    check(pull["title"] == f"Update Sleek to v{version}", "unexpected release PR title")
    for associated in run.get("pull_requests", []):
        if associated["number"] == pull["number"]:
            check(associated["head"]["sha"] == head["sha"] and
                  associated["base"]["sha"] == base["sha"], "candidate run used a stale PR snapshot")
            break
    else:
        check(not run.get("pull_requests", []), "candidate run belongs to a different PR")
    check(pull["changed_files"] == 1 and len(changed) == 1 and
          changed[0]["filename"] == FORMULA and changed[0]["status"] == "modified",
          "promotion must change only Formula/sleek.rb")


def check_rules(rules):
    check({"pull_request", "non_fast_forward", "deletion"} <= {r["type"] for r in rules},
          "tap main does not have required branch protections")
    check(any(
        rule["type"] == "required_status_checks" and
        rule["parameters"].get("strict_required_status_checks_policy") is True and
        {"context": GATE, "integration_id": ACTIONS_APP_ID} in rule["parameters"]["required_status_checks"]
        for rule in rules
    ), f"{GATE} is not a strict, GitHub Actions required status check")


def check_jobs(jobs, sha):
    gates = [job for job in jobs["jobs"] if job["name"] == GATE]
    check(len(gates) == 1 and gates[0]["status"] == "completed" and
          gates[0]["conclusion"] == "success" and gates[0]["head_sha"] == sha, "candidate gate did not pass in the current attempt")


def check_latest(release, version):
    check(release["tag_name"] == f"v{version}" and
          not release["draft"] and not release["prerelease"],
          "candidate is not the latest published stable Sleek release")


def release_asset(version, name, limit):
    with urlopen(f"{RELEASE_ROOT}/v{version}/{name}", timeout=25) as response:
        data = response.read(limit + 1)
    check(len(data) <= limit, f"oversized release asset: {name}")
    return data


def formula_at(sha):
    check(SHA.fullmatch(sha or ""), "invalid formula revision")
    blob = tap(f"contents/{FORMULA}?ref={sha}")
    check(blob["encoding"] == "base64" and blob["type"] == "file" and
          0 < blob["size"] <= 64 * 1024, "unexpected candidate formula blob")
    return base64.b64decode(blob["content"])


def version_tuple(version):
    return tuple(int(part) for part in version.split("."))


def candidate_from(run, version):
    branch = run["head_branch"]
    pulls = tap("pulls", "-X", "GET", "-f", "state=open", "-f", "base=main",
                "-f", f"head=hubtwork:{branch}", "-F", "per_page=2")
    check(len(pulls) == 1, "cannot identify a unique open release PR")
    number = int(pulls[0]["number"])
    pull = tap(f"pulls/{number}")
    check_pull(run, pull, tap(f"pulls/{number}/files?per_page=2"), version)
    return pull


def promote(event):
    run_id = int(event["workflow_run"]["id"])
    run = tap(f"actions/runs/{run_id}")
    check(run["run_attempt"] == event["workflow_run"]["run_attempt"], "candidate run was rerun")
    version = release_version(run, tap("actions/workflows/sleek-candidate.yml")["id"])
    pull = candidate_from(run, version)
    number = int(pull["number"])
    sha = run["head_sha"]
    check_jobs(tap(f"actions/runs/{run_id}/attempts/{run['run_attempt']}/jobs"), sha)
    check_rules(tap("rules/branches/main"))
    check_latest(api(f"repos/{RELEASE_REPO}/releases/latest"), version)
    formula = formula_at(sha)
    published_version = candidate_version(formula_at(pull["base"]["sha"]))
    check(version_tuple(version) > version_tuple(published_version), "candidate would not advance the tap version")
    released = release_asset(version, "sleek.rb", 64 * 1024)
    sums = release_asset(version, "SHA256SUMS", 64 * 1024)
    check(verify(formula, released, sums.decode()) == version, "candidate formula version differs")
    current = tap(f"pulls/{number}")
    check(current["state"] == "open" and not current["draft"] and
          current["head"]["sha"] == sha and current["base"]["sha"] == pull["base"]["sha"] and
          current["base"]["ref"] == "main", "PR changed while validating its assets")
    check_latest(api(f"repos/{RELEASE_REPO}/releases/latest"), version)
    merged = tap(f"pulls/{number}/merge", "-X", "PUT", "-f", "merge_method=squash", "-f", f"sha={sha}")
    if not merged.get("merged"):
        raise RuntimeError("GitHub did not merge the candidate through branch protections")
    print(f"Merged Sleek v{version} formula, exact candidate {sha}")
    return version


def main():
    try:
        version = promote(json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text()))
    except Ineligible as error:
        print(f"No promotion: {error}")
        return 0
    except (KeyError, OSError, ValueError, subprocess.SubprocessError, RuntimeError) as error:
        print(f"Tap promotion failed: {error}", file=sys.stderr)
        return 1
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as output:
        print(f"version={version}", file=output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
