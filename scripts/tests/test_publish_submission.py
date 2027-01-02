import json, pathlib, subprocess, sys, tempfile, unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "pipeline" / "publish_submission.py"


def run(root, body):
    p = pathlib.Path(root) / "body.json"
    p.write_text(json.dumps(body), encoding="utf-8")
    return subprocess.run([sys.executable, str(SCRIPT), str(p), root], capture_output=True, text=True)


class PublishSubmission(unittest.TestCase):
    def test_writes_new_synthesis_report(self):
        with tempfile.TemporaryDirectory() as d:
            r = run(d, {"version": 1, "agent": "a", "files": [{"path": "synthesis/monthly-2026-12-31.json", "content": {"version": 5}}]})
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(r.stdout.strip(), "synthesis")
            self.assertEqual(json.loads((pathlib.Path(d) / "synthesis/monthly-2026-12-31.json").read_text(encoding="utf-8")), {"version": 5})

    def test_rejects_paths_outside_publish_kinds(self):
        with tempfile.TemporaryDirectory() as d:
            for path in ("nodes/e-1.md", "registry.json", "synthesis/../nodes/x.json", "trends/candidates/2027-01-01-a.json"):
                r = run(d, {"version": 1, "agent": "a", "files": [{"path": path, "content": {}}]})
                self.assertNotEqual(r.returncode, 0, path)

    def test_rejects_existing_file_and_mixed_kinds(self):
        with tempfile.TemporaryDirectory() as d:
            (pathlib.Path(d) / "synthesis").mkdir()
            (pathlib.Path(d) / "synthesis/weekly-2026-12-27.json").write_text("{}", encoding="utf-8")
            self.assertNotEqual(run(d, {"version": 1, "agent": "a", "files": [{"path": "synthesis/weekly-2026-12-27.json", "content": {}}]}).returncode, 0)
            mixed = [{"path": "synthesis/weekly-2027-01-03.json", "content": {}}, {"path": "trends/bindings/2027-01-03-a.json", "content": {}}]
            self.assertNotEqual(run(d, {"version": 1, "agent": "a", "files": mixed}).returncode, 0)

    def test_discovery_needs_run_audit(self):
        with tempfile.TemporaryDirectory() as d:
            r = run(d, {"version": 1, "agent": "a", "files": [{"path": "discovery/sources/2027-01-02-x.json", "content": {}}]})
            self.assertNotEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main()
