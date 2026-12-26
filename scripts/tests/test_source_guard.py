import sys as _sys, pathlib as _pl  # scripts/ is grouped into subfolders; make sibling groups importable
_sys.path[:0] = [str(_pl.Path(__file__).resolve().parents[1] / _d) for _d in ('core', 'guards', 'pipeline', 'tests')]
import unittest,copy
from source_guard import validate,check_delta
OLD={"version":1,"groups":[{"id":"wireless","title":"Wireless","seeds":["old.org"]}]}
NEW=copy.deepcopy(OLD);NEW["groups"][0]["seeds"].append("new.org")
REC={"version":1,"kind":"incremental","agent":"test-agent","date":"2026-12-24","base_sha":"a"*40,"limitations":"synthetic test only","candidates":[{"domain":"new.org","group":"wireless","checked_date":"2026-12-24","query":"test query","status":"admitted","role":"research","title":"test source","source_url":"https://www.new.org/test","verification":"example review"}]}
class Sources(unittest.TestCase):
 def test_add(self): self.assertEqual(check_delta(OLD,NEW,REC),[("wireless","new.org")])
 def test_wrong_host(self):
  r=copy.deepcopy(REC);r["candidates"][0]["source_url"]="https://notnew.org"
  with self.assertRaises(ValueError): check_delta(OLD,NEW,r)
 def test_remove(self):
  n=copy.deepcopy(NEW);n["groups"][0]["seeds"].remove("old.org")
  with self.assertRaises(ValueError):check_delta(OLD,n,REC)
 def test_unreviewed_add(self):
  n=copy.deepcopy(NEW);n["groups"][0]["seeds"].append("extra.org")
  with self.assertRaises(ValueError):check_delta(OLD,n,REC)
 def test_held(self):
  r=copy.deepcopy(REC);r["candidates"][0]["status"]="held";r["candidates"][0]["next_check"]="try again"
  self.assertEqual(check_delta(OLD,OLD,r),[])
 def test_wrong_base(self):
  r=copy.deepcopy(REC);r["base_sha"]="latest"
  with self.assertRaises(ValueError):validate(r,NEW)
 def test_existing(self):
  r=copy.deepcopy(REC);r["candidates"][0].update(domain="old.org",source_url="https://old.org")
  with self.assertRaises(ValueError):check_delta(OLD,OLD,r)
 def test_duplicate_candidate(self):
  r=copy.deepcopy(REC);r["candidates"].append(r["candidates"][0])
  with self.assertRaises(ValueError):validate(r,NEW)
if __name__=="__main__":unittest.main()
