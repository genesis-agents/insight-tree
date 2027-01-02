"""Write an Agent "publish" upload (synthesis report, trend bindings, discovery audit)
into the working tree. Pure additive: every file must be new on main and match the
kind's path pattern; one kind per upload. Fact/quality validation is NOT done here:
the same guard the quality gate uses runs on the resulting branch afterwards.

Issue body: {"version":1,"agent":"...","files":[{"path":"synthesis/monthly-2026-12-31.json","content":{...}}]}
Prints the branch kind (synthesis|trends|discovery) on success.
"""
import json, pathlib, re, sys

KINDS = {
    "synthesis": re.compile(r"synthesis/[a-z0-9][a-z0-9-]*\.json"),
    "trends": re.compile(r"trends/bindings/\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.json"),
    "discovery": re.compile(r"discovery/(runs|sources)/\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.json"),
}
MAX_FILES = 3


def fail(msg):
    sys.exit("Publish upload rejected: " + msg)


def main(body_path, root="."):
    root = pathlib.Path(root)
    try:
        sub = json.loads(pathlib.Path(body_path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        fail(f"body is not JSON ({e})")
    if not isinstance(sub, dict) or sub.get("version") != 1 or not isinstance(sub.get("agent"), str) or not sub["agent"].strip():
        fail("version 1 and a non-empty agent are required")
    files = sub.get("files")
    if not isinstance(files, list) or not 1 <= len(files) <= MAX_FILES:
        fail(f"files must list 1-{MAX_FILES} entries")
    kinds, paths = set(), set()
    for f in files:
        if not isinstance(f, dict) or set(f) != {"path", "content"} or not isinstance(f["content"], dict):
            fail("each file needs exactly path and a JSON object content")
        p = f["path"]
        kind = next((k for k, rx in KINDS.items() if isinstance(p, str) and rx.fullmatch(p)), None)
        if kind is None:
            fail(f"path not allowed: {p!r}")
        if p in paths:
            fail(f"duplicate path {p}")
        if (root / p).exists():
            fail(f"{p} already exists on main; publishing is append-only")
        kinds.add(kind); paths.add(p)
    if len(kinds) != 1:
        fail("one kind per upload (synthesis, trends or discovery)")
    if kinds == {"discovery"} and not any(p.startswith("discovery/runs/") for p in paths):
        fail("a discovery upload must include its run audit")
    for f in files:
        target = root / f["path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(f["content"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(kinds.pop())


if __name__ == "__main__":
    main(*sys.argv[1:])
