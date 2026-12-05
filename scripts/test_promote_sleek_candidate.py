import base64
import copy
import hashlib
import unittest
from unittest.mock import patch

import promote_sleek_candidate as promotion
from verify_sleek_release import RELEASE_ROOT, TARGETS

HEAD = "a" * 40
BASE = "b" * 40
TAP = {"full_name": promotion.TAP}
BRANCH = "release/sleek-v0.5.0"
RUN = {
    "id": 91, "path": promotion.CANDIDATE, "event": "pull_request", "workflow_id": 62,
    "status": "completed", "conclusion": "success", "head_repository": TAP, "repository": TAP,
    "head_branch": BRANCH, "head_sha": HEAD, "run_attempt": 1, "pull_requests": [],
}
PULL = {
    "number": 17, "state": "open", "draft": False, "merged": False, "changed_files": 1,
    "title": "Update Sleek to v0.5.0",
    "head": {"repo": TAP, "ref": BRANCH, "sha": HEAD},
    "base": {"repo": TAP, "ref": "main", "sha": BASE},
}
RULES = [
    {"type": "pull_request"}, {"type": "non_fast_forward"}, {"type": "deletion"},
    {
        "type": "required_status_checks",
        "parameters": {
            "strict_required_status_checks_policy": True,
            "required_status_checks": [{"context": promotion.GATE, "integration_id": 15368}],
        },
    },
]
GATE = {
    "jobs": [{"name": promotion.GATE, "head_sha": HEAD, "status": "completed",
              "conclusion": "success"}],
}
LATEST = {"tag_name": "v0.5.0", "draft": False, "prerelease": False}
NAMES = [f"sleek-v0.5.0-{target}.tar.gz" for target in TARGETS]
FORMULA = ('  version "0.5.0"\n' + ''.join(
    f'  url "{RELEASE_ROOT}/v0.5.0/{name}"\n  sha256 "{"d" * 64}"\n' for name in NAMES
)).encode()
SUMS = "".join(f"{'d' * 64}  {name}\n" for name in NAMES) + hashlib.sha256(FORMULA).hexdigest() + "  sleek.rb\n"


def file(blob):
    return {"type": "file", "encoding": "base64", "size": len(blob),
            "content": base64.b64encode(blob).decode()}


class PromotionTest(unittest.TestCase):
    def simulate(self, updates=None, *, released=FORMULA, second_pull=None):
        responses = {
            "actions/runs/91": RUN,
            "actions/workflows/sleek-candidate.yml": {"id": 62},
            "actions/runs/91/attempts/1/jobs": GATE,
            "pulls": [PULL],
            "pulls/17": PULL,
            "pulls/17/files?per_page=2": [{"filename": promotion.FORMULA, "status": "modified"}],
            "rules/branches/main": RULES,
            f"contents/{promotion.FORMULA}?ref={HEAD}": file(FORMULA),
            f"contents/{promotion.FORMULA}?ref={BASE}": file(b'  version "0.4.0"\n'),
            "pulls/17/merge": {"merged": True},
        }
        latest = LATEST
        for path, data in (updates or {}).items():
            if path == "latest":
                latest = data
            else:
                responses[path] = data
        pull_reads = 0
        merges = []

        def tap(path, *args):
            nonlocal pull_reads
            if path == "pulls/17":
                pull_reads += 1
                if second_pull is not None and pull_reads == 2:
                    return copy.deepcopy(second_pull)
            if path == "pulls/17/merge":
                merges.append((path, args))
            return copy.deepcopy(responses[path])

        with patch.object(promotion, "tap", side_effect=tap), patch.object(
            promotion, "api", return_value=latest
        ), patch.object(promotion, "release_asset", side_effect=[released, SUMS.encode()]):
            try:
                result = promotion.promote({"workflow_run": {"id": 91, "run_attempt": 1}})
            except ValueError:
                result = None
        return result, merges

    def test_only_exact_eligible_revision_reaches_non_bypass_squash(self):
        result, merges = self.simulate()
        self.assertEqual("0.5.0", result)
        self.assertEqual(
            [("pulls/17/merge", ("-X", "PUT", "-f", "merge_method=squash", "-f", f"sha={HEAD}"))],
            merges,
        )

    def test_ineligible_inputs_never_reach_merge(self):
        cases = {
            "fork": {"actions/runs/91": RUN | {"head_repository": {"full_name": "someone/tap"}}},
            "wrong workflow": {"actions/runs/91": RUN | {"workflow_id": 63}},
            "wrong run attempt": {"actions/runs/91": RUN | {"run_attempt": 2}},
            "different head": {"pulls/17": PULL | {"head": PULL["head"] | {"sha": "c" * 40}}},
            "draft": {"pulls/17": PULL | {"draft": True}},
            "stale base": {"actions/runs/91": RUN | {"pull_requests": [{
                "number": 17, "head": {"sha": HEAD}, "base": {"sha": "d" * 40},
            }]}},
            "two files": {"pulls/17": PULL | {"changed_files": 2}},
            "missing required protection": {"rules/branches/main": RULES[:-1]},
            "failed gate": {"actions/runs/91/attempts/1/jobs": {
                "jobs": [GATE["jobs"][0] | {"conclusion": "failure"}],
            }},
            "gate wrong head": {"actions/runs/91/attempts/1/jobs": {
                "jobs": [GATE["jobs"][0] | {"head_sha": "c" * 40}],
            }},
            "not latest": {"latest": LATEST | {"tag_name": "v0.6.0"}},
            "downgrade": {f"contents/{promotion.FORMULA}?ref={BASE}": file(b'  version "0.6.0"\n')},
        }
        for name, updates in cases.items():
            with self.subTest(case=name):
                self.assertEqual((None, []), self.simulate(updates))
        self.assertEqual((None, []), self.simulate(released=FORMULA + b"# modified\n"))
        self.assertEqual((None, []), self.simulate(
            second_pull=PULL | {"head": PULL["head"] | {"sha": "c" * 40}},
        ))


if __name__ == "__main__":
    unittest.main()
