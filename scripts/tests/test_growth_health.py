import pathlib, sys, tempfile, unittest
from datetime import datetime, timezone

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1] / "pipeline")]
from growth_health import evaluate, render, check_collector, check_leases, check_derived, check_uploads, check_audits

NOW = datetime(2027, 1, 2, 17, 0, tzinfo=timezone.utc)  # 12:00 Toronto


def reg(checked="2027-01-02", queue=()):
    return {"nodes": [{"id": "e-1", "kind": "evidence", "checked_date": checked}],
            "trends": {"binding_queue": list(queue)}}


def state(slot="2027-01-02T10:00", role="discovery", structure="2026-12-30T13:00", **kw):
    rounds = [{"slot": slot, "role": role, "outcome": "completed"},
              {"slot": structure, "role": "structure", "outcome": "budget"}]
    return {"rounds": rounds, "halted": False, "cooldown_until": None, **kw}


class GrowthHealth(unittest.TestCase):
    def run_checks(self, r, s, units=()):
        with tempfile.TemporaryDirectory() as d:
            return {name: ok for name, ok, _ in evaluate(pathlib.Path(d), r, s, list(units), NOW)}

    def test_all_moving_is_healthy(self):
        self.assertTrue(all(self.run_checks(reg(), state()).values()))

    def test_scheduler_silent_for_a_day_is_a_stall(self):
        got = self.run_checks(reg(), state(slot="2026-12-31T10:00", structure="2026-12-31T10:00"))
        self.assertFalse(got["调度器运行"])

    def test_halt_and_cooldown_are_stalls(self):
        self.assertFalse(self.run_checks(reg(), state(halted=True, halt_reason="429"))["调度器运行"])
        self.assertFalse(self.run_checks(reg(), state(cooldown_until="2027-01-02T18:00:00Z"))["调度器运行"])

    def test_evidence_older_than_two_days(self):
        self.assertFalse(self.run_checks(reg(checked="2026-12-29"), state())["证据入库"])

    def test_closed_period_without_report_after_grace(self):
        late = {"action": "initial", "cadence": "monthly", "period_end": "2026-11-30"}
        fresh = {"action": "initial", "cadence": "monthly", "period_end": "2026-12-31"}
        self.assertFalse(self.run_checks(reg(), state(), [late])["周期报告"])
        self.assertTrue(self.run_checks(reg(), state(), [fresh])["周期报告"])

    def test_binding_queue_with_no_recent_comparison(self):
        self.assertFalse(self.run_checks(reg(queue=[{"id": "p", "evidence_id": "e-1"}]), state())["命题对照"])

    def test_structure_unreviewed_for_over_a_week(self):
        self.assertFalse(self.run_checks(reg(), state(structure="2026-12-20T10:00"))["结构审视"])

    def test_render_counts_stalled(self):
        with tempfile.TemporaryDirectory() as d:
            res = evaluate(pathlib.Path(d), reg(checked="2026-12-01"), state(), [], NOW)
        bad, body = render(res, NOW, "a" * 40)
        self.assertEqual(bad, 1)
        self.assertIn("停滞", body)




class NewDimensions(unittest.TestCase):
    def test_collector(self):
        ok = {"halted": False, "lease": None, "sources": {"a.com": {"cooldown_until": "2027-01-05"}},
              "rounds": [{"date": "2027-01-02", "slot": "10:00", "outcome": "completed", "ended_at": "2027-01-02T15:30:00Z", "attempted": 60, "candidates": 40}]}
        self.assertTrue(check_collector(ok, NOW)[0]);self.assertIn("冷却中站点 1", check_collector(ok, NOW)[1])
        self.assertFalse(check_collector({**ok, "halted": True, "halt_reason": "source_429"}, NOW)[0])
        self.assertFalse(check_collector({**ok, "lease": {"owner": "gh-1", "started_at": "2027-01-02T00:45:00Z"}}, NOW)[0])
        self.assertFalse(check_collector({**ok, "rounds": [{**ok["rounds"][0], "ended_at": "2026-12-31T10:00:00Z"}]}, NOW)[0])

    def test_orphan_lease_in_any_lane(self):
        fresh = {"lease": None, "leases": [{"branch": "intake/issue-1-2-1", "acquired_at": "2027-01-02T16:00:00Z"}]}
        self.assertTrue(check_leases({"intake": fresh, "research": {"lease": None}}, NOW)[0])
        stale = {"lease": {"branch": "synthesis/issue-9-1-1", "acquired_at": "2027-01-02T01:00:00Z"}}
        self.assertFalse(check_leases({"intake": fresh, "research": stale}, NOW)[0])

    def test_derived_and_uploads(self):
        t = datetime(2027, 1, 2, 16, 30, tzinfo=timezone.utc)
        self.assertTrue(check_derived({"main_sha": "a" * 40}, "a" * 40, t, NOW)[0])
        self.assertTrue(check_derived({"main_sha": "b" * 40}, "a" * 40, t, NOW)[0])
        self.assertFalse(check_derived({"main_sha": "b" * 40}, "a" * 40, datetime(2027, 1, 2, 12, tzinfo=timezone.utc), NOW)[0])
        self.assertTrue(check_uploads([{"number": 5, "createdAt": "2027-01-01T13:00:00Z"}], NOW)[0])
        self.assertFalse(check_uploads([{"number": 4, "createdAt": "2026-12-28T13:00:00Z"}], NOW)[0])
        ok, msg = check_uploads([{"number": 4, "createdAt": "2026-12-28T13:00:00Z", "labels": [{"name": "held-review"}]}], NOW)
        self.assertFalse(ok);self.assertIn("待审记录", msg)

    def test_audits(self):
        with tempfile.TemporaryDirectory() as d:
            runs = pathlib.Path(d) / "discovery" / "runs"; runs.mkdir(parents=True)
            (runs / "2027-01-01-evening.json").write_text("{}"); (runs / "2027-01-02-lane.json").write_text("{}")
            self.assertTrue(check_audits(pathlib.Path(d), NOW.date())[0])
            (runs / "2027-01-01-evening.json").unlink(); (runs / "2026-12-30-morning.json").write_text("{}")
            self.assertFalse(check_audits(pathlib.Path(d), NOW.date())[0])


if __name__ == "__main__":
    unittest.main()
