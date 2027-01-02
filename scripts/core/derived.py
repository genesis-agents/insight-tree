"""Derived views (registry.json, TREE.md, tree.html) are generated, not committed.

registry_at(sha) returns the registry for any commit: historical commits that still
carry a committed registry.json are read as-is; newer ones are rebuilt from that
commit's own sources and scripts in a temporary export, so every lane reads the same
deterministic snapshot without sharing a file in pull requests.
"""
import io, json, os, pathlib, subprocess, sys, tarfile, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
_CACHE = {}


def _git(*args, root=ROOT, binary=False):
    out = subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=True)
    return out.stdout if binary else out.stdout.decode("utf-8").strip()


def registry_at(sha, root=ROOT):
    sha = _git("rev-parse", f"{sha}^{{commit}}", root=root)
    if sha in _CACHE:
        return _CACHE[sha]
    try:
        data = json.loads(_git("show", f"{sha}:registry.json", root=root))
    except subprocess.CalledProcessError:
        with tempfile.TemporaryDirectory() as tmp:
            archive = _git("archive", "--format=tar", sha, root=root, binary=True)
            with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
                tar.extractall(tmp)
            # Only the snapshot is wanted here: the caller's branch-specific CI guards (which
            # read GITHUB_ACTIONS/GITHUB_REF_NAME and need .git) must not run in the export.
            env = {k: v for k, v in os.environ.items() if k not in ("GITHUB_ACTIONS", "GITHUB_REF_NAME")}
            env["PYTHONUTF8"] = "1"
            done = subprocess.run([sys.executable, "scripts/core/rebuild.py"], cwd=tmp, env=env,
                                  capture_output=True, text=True, encoding="utf-8")
            if done.returncode:
                raise RuntimeError(f"rebuild of {sha[:7]} failed: {done.stderr[-800:]}")
            data = json.loads((pathlib.Path(tmp) / "registry.json").read_text(encoding="utf-8"))
    _CACHE[sha] = data
    return data


SNAPSHOT_MAX_AGE_DAYS = 3


def snapshot_base(declared, live, paths, root=ROOT, max_age_days=SNAPSHOT_MAX_AGE_DAYS):
    """An Agent's artifact is a snapshot of main at its declared base_sha. Other lanes keep
    merging while it is written, so the declared base is accepted when it is on main, at
    most max_age_days old, and none of `paths` (what the artifact depends on / competes
    with) changed since. Otherwise the exact live main is required, as before."""
    if not isinstance(declared, str) or declared == live:
        return live
    if subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor", declared, live],
                      capture_output=True).returncode != 0:
        return live
    if _git("diff", "--name-only", "--no-renames", declared, live, "--", *paths, root=root):
        return live
    from datetime import datetime, timezone
    when = datetime.fromisoformat(_git("show", "-s", "--format=%cI", declared, root=root))
    return declared if (datetime.now(timezone.utc) - when).days < max_age_days else live


def registry_text_at(sha, root=ROOT):
    return json.dumps(registry_at(sha, root), ensure_ascii=False)


if __name__ == "__main__":
    print(json.dumps(registry_at(sys.argv[1] if len(sys.argv) > 1 else "HEAD")["nodes"][:1], ensure_ascii=False))
