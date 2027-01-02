import pathlib, sys, tempfile, unittest
from datetime import datetime, timezone

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1] / "pipeline")]
from growth_health import evaluate, render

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


if __name__ == "__main__":
    unittest.main()
