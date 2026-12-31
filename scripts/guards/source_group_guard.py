"""One-time, operator-authorized security group addition. No new domain admission."""
import copy
import json
import pathlib
import subprocess
import sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "scripts" / "guards")]
from source_guard import domains, seeds, req

INITIAL_SECURITY_SEEDS = frozenset({
    "cloudflare.com", "akamai.com", "fortinet.com", "paloaltonetworks.com",
    "airia.com", "arcticwolf.com", "nsa.gov", "nist.gov", "f5.com",
    "proofpoint.com", "aviatrix.ai",
})
# The authorization applies to this specific transition, not an open-ended
# ability to add other groups or modify source admission or research evidence.
ALLOWED = {
    ("M", "discovery/radar.json"), ("M", "scripts/core/growth_policy.py"),
    ("M", "DISCOVERY.md"), ("M", "SCHEDULER.md"), ("M", "SOURCE_RADAR.md"),
    ("M", ".github/workflows/quality.yml"),
    ("A", "scripts/guards/source_group_guard.py"),
    ("A", "scripts/tests/test_security_group.py"),
}

def group_delta(old, new):
    seeds(old)
    seeds(new)
    req(len(old["groups"]) == 8 and len(new["groups"]) == 9,
        "only the authorized eighth-to-ninth group transition is permitted")
    group = new["groups"][-1]
    req(group.get("id") == "security" and all(g["id"] != "security" for g in old["groups"]),
        "must append the independent security group exactly once")
    req(set(group) == {"id", "title", "roles", "seeds", "questions"}
        and isinstance(group["title"], str) and group["title"].strip()
        and isinstance(group["roles"], list) and bool(group["roles"])
        and all(isinstance(r,str) and r.strip() for r in group["roles"])
        and isinstance(group["questions"], list) and bool(group["questions"])
        and all(isinstance(q,str) and q.strip() for q in group["questions"]),
        "complete formal group metadata required")
    req(set(group["seeds"]) == INITIAL_SECURITY_SEEDS
        and INITIAL_SECURITY_SEEDS <= domains(old),
        "initial group must reuse exactly its eleven already-admitted domains")
    expected = copy.deepcopy(old)
    expected["groups"].append(copy.deepcopy(group))
    req(expected == new, "original radar groups, source domains and limits must be unchanged")
    req(domains(old) == domains(new), "new domain admissions must use the existing independent source-admission guard")
    return len(group["seeds"])

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()

def guard():
    base = git("rev-parse", "refs/remotes/origin/main")
    req(git("merge-base", base, "HEAD") == base, "latest main required")
    diff = set(tuple(line.split("\t")) for line in git("diff", "--name-status", "--no-renames", base+"...HEAD").splitlines())
    req(diff == ALLOWED, "only the explicitly authorized security group configuration, mapping, guard, tests and docs may change")
    old = json.loads(git("show", base+":discovery/radar.json"))
    new = json.loads((ROOT/"discovery"/"radar.json").read_text(encoding="utf-8"))
    count = group_delta(old,new)
    print(f"Security group gate: ninth group, {count} existing domains, no new domain admissions or knowledge changes")

if __name__ == "__main__":
    guard()
