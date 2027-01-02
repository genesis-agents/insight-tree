import sys as _sys,pathlib as _pl
_sys.path[:0]=[str(_pl.Path(__file__).resolve().parents[1]/d) for d in ("core","pipeline","guards","tests")]
import unittest
from datetime import date
from synthesis_cycle import containing, last_closed, missing_initial_periods, revision_path, review_delta, decide_revision


class PeriodTests(unittest.TestCase):
    def test_week_closed_only(self):
        p=last_closed(date(2026,12,29),"weekly")
        self.assertEqual((p.start,p.end),(date(2026,12,21),date(2026,12,27)))
    def test_month_independent_of_week(self):
        self.assertEqual(last_closed(date(2027,1,1),"monthly").end,date(2026,12,31))
    def test_quarter_independent_of_week(self):
        p=last_closed(date(2027,1,1),"quarterly")
        self.assertEqual((p.start,p.end),(date(2026,10,1),date(2026,12,31)))
    def test_leap_month(self):
        self.assertEqual(containing(date(2028,2,5),"monthly").end,date(2028,2,29))
    def test_all_independently_due(self):
        due=missing_initial_periods(date(2027,1,1),{
            "weekly":date(2026,12,20),"monthly":date(2026,11,30),"quarterly":date(2026,9,30),"yearly":date(2025,12,31)})
        self.assertEqual({p.key for p in due},{"weekly-2026-12-27","monthly-2026-12-31","quarterly-2026-12-31","yearly-2026-12-31"})
    def test_missed_weeks_catch_up(self):
        due=missing_initial_periods(date(2027,1,11),{
            "weekly":date(2026,12,20),"monthly":date(2026,12,31),"quarterly":date(2026,12,31),"yearly":date(2026,12,31)})
        self.assertEqual([p.key for p in due],["weekly-2026-12-27","weekly-2027-01-03","weekly-2027-01-10"])
    def test_no_duplicate_when_published(self):
        self.assertEqual(missing_initial_periods(date(2027,1,1),{
            "weekly":date(2026,12,27),"monthly":date(2026,12,31),"quarterly":date(2026,12,31),"yearly":date(2026,12,31)}),[])
    def test_invalid_watermark_rejected(self):
        with self.assertRaises(ValueError):
            missing_initial_periods(date(2027,1,1),{"weekly":date(2026,12,25)})


class RevisionTests(unittest.TestCase):
    def setUp(self):
        self.p=containing(date(2026,12,24),"weekly")
    def test_late_evidence_after_original_report(self):
        ids=review_delta(self.p,{"old":date(2026,12,22),"late":date(2026,12,23),
                                "new_week":date(2026,12,28),"unknown":None},{"old"})
        self.assertEqual(ids,{"late"})
    def test_unchanged_only_records_review(self):
        self.assertEqual(decide_revision(self.p,1,{"late"},False,"No judgment changed")["action"],"record_review")
    def test_material_revision_keeps_original(self):
        result=decide_revision(self.p,1,{"late"},True,"Evidence changes a defined judgment")
        self.assertEqual(result["previous_report"],"synthesis/weekly-2026-12-27.json")
        self.assertEqual(result["path"],"synthesis/weekly-2026-12-27-r002.json")
    def test_second_revision_chain(self):
        result=decide_revision(self.p,2,{"late2"},True,"New contrary verified evidence")
        self.assertEqual(result["previous_report"],"synthesis/weekly-2026-12-27-r002.json")
        self.assertEqual(result["path"],"synthesis/weekly-2026-12-27-r003.json")
    def test_no_empty_material_revision(self):
        with self.assertRaises(ValueError):
            decide_revision(self.p,1,set(),True,"No evidence")
    def test_reviewed_evidence_does_not_trigger_again(self):
        delta=review_delta(self.p,{"late":date(2026,12,23)},{"late"})
        self.assertEqual(decide_revision(self.p,1,delta,False,"Already reviewed")["action"],"none")
    def test_late_evidence_can_affect_three_periods(self):
        day=date(2026,12,23)
        for cadence in ("weekly","monthly","quarterly"):
            self.assertEqual(review_delta(containing(day,cadence),{"late":day},set()),{"late"})


class EveryCadenceOverAYear(unittest.TestCase):
    def test_each_closed_period_falls_due_once_the_next_day(self):
        from datetime import timedelta
        from synthesis_cycle import CADENCES
        self.assertIn("yearly",CADENCES)
        self.assertEqual(containing(date(2027,6,15),"yearly").end,date(2027,12,31))
        pub={c:date(2026,12,31) for c in CADENCES};pub["weekly"]=date(2026,12,27)
        got={c:[] for c in CADENCES};d=date(2027,1,1)
        while d<=date(2028,1,10):
            for per in missing_initial_periods(d,pub):
                self.assertEqual(d,per.end+timedelta(days=1))
                got[per.cadence].append(per.end);pub[per.cadence]=per.end
            d+=timedelta(days=1)
        self.assertEqual({c:len(v) for c,v in got.items()},{"weekly":54,"monthly":12,"quarterly":4,"yearly":1})
        self.assertEqual(got["yearly"],[date(2027,12,31)])


class FreshestFirst(unittest.TestCase):
    def test_newest_missing_report_is_planned_first_and_old_backlog_stays(self):
        from synthesis_cycle import plan
        units=plan(date(2027,1,4),"a"*40,{},{"nodes":[]},lambda sha:{"nodes":[]},{"as_of":"2026-09-01"})
        firsts=[(u["cadence"],u["period_end"]) for u in units]
        self.assertEqual(firsts[0],("weekly","2027-01-03"))
        self.assertIn(("quarterly","2026-09-30"),firsts)
        self.assertLess(firsts.index(("monthly","2026-12-31")),firsts.index(("quarterly","2026-09-30")))

class YearlyStartsAtIntroduction(unittest.TestCase):
    def test_first_yearly_report_is_2026_not_earlier(self):
        from synthesis_cycle import plan
        units=plan(date(2027,1,2),"a"*40,{},{"nodes":[]},lambda sha:{"nodes":[]},{"as_of":"2026-09-01"})
        years=[u["period_end"] for u in units if u["cadence"]=="yearly"]
        self.assertEqual(years,["2026-12-31"])
        self.assertIn(("quarterly","2026-06-30"),[(u["cadence"],u["period_end"]) for u in units])

if __name__=="__main__":
    unittest.main(verbosity=2)
