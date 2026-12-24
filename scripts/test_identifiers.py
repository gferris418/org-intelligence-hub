"""Focused lifecycle, coverage and resolution regressions."""
import copy
import unittest
from scripts.validate_ids import propose, resolve, validate

SPEC = {"types":["FLD","FIL"],"scopes":["GLB"]}
ROOT = {"type":"FLD","scope":"GLB","parent":None,"aliases":[],"mnemonic":"ROOT"}
FILE = {"type":"FIL","scope":"GLB","parent":"dir:.","aliases":["native-a"],"mnemonic":"A"}
EMPTY = {"schema_version":1,"entries":[]}


class IdentifierTests(unittest.TestCase):
    def setUp(self):
        self.expected = {"dir:.":ROOT,"file:a":FILE}
        self.ledger = propose(EMPTY,self.expected,SPEC)

    def test_idempotent_and_resolve(self):
        self.assertEqual(self.ledger,propose(self.ledger,self.expected,SPEC))
        row = resolve(self.ledger,"native-a")
        self.assertEqual(row,resolve(self.ledger,row["uid"]))
        self.assertEqual(row,resolve(self.ledger,"file:a"))

    def test_duplicate_serial(self):
        bad = copy.deepcopy(self.ledger)
        bad["entries"][1]["uid"] = bad["entries"][1]["uid"].replace("0000000002","0000000001")
        self.assertTrue(any("serial" in x for x in validate(bad,self.expected,SPEC)))

    def test_missing_and_stale(self):
        added = dict(self.expected, **{"file:b":dict(FILE, aliases=[])})
        self.assertTrue(any("missing identity" in x for x in validate(self.ledger,added,SPEC)))
        with self.assertRaisesRegex(ValueError,"move/retirement"):
            propose(self.ledger,{"dir:.":ROOT},SPEC)

    def test_move_preserves_serial_and_history(self):
        moved = copy.deepcopy(self.ledger)
        row = resolve(moved,"native-a")
        row["previous_locators"].append("file:a")
        row["locator"] = "file:b"
        expected = {"dir:.":ROOT,"file:b":FILE}
        self.assertEqual([],validate(moved,expected,SPEC,self.ledger))
        self.assertEqual(resolve(self.ledger,"native-a")["uid"],row["uid"])
        row["previous_locators"] = []
        self.assertTrue(any("move missing" in x for x in validate(moved,expected,SPEC,self.ledger)))

    def test_retired_id_never_reused(self):
        retired = copy.deepcopy(self.ledger)
        row = resolve(retired,"native-a")
        row["status"] = "retired"
        expected = {"dir:.":ROOT,"file:b":dict(FILE,aliases=["native-b"])}
        next_ledger = propose(retired,expected,SPEC)
        self.assertNotEqual(row["uid"],resolve(next_ledger,"native-b")["uid"])
        self.assertEqual("retired",resolve(next_ledger,"native-a")["status"])
        self.assertTrue(any("removed or changed" in x for x in validate({"entries":[next_ledger["entries"][0],next_ledger["entries"][-1]]},expected,SPEC,retired)))

    def test_alias_collision_and_bad_parent(self):
        bad = copy.deepcopy(self.ledger)
        bad["entries"][0]["aliases"] = ["native-a"]
        bad["entries"][1]["parent_uid"] = bad["entries"][1]["uid"]
        errors = validate(bad,self.expected,SPEC)
        self.assertTrue(any("duplicate UID or alias" in x for x in errors))
        self.assertTrue(any("parent" in x for x in errors))

    def test_move_back_to_prior_path(self):
        moved = copy.deepcopy(self.ledger)
        row = resolve(moved,"native-a")
        row["previous_locators"].append("file:a")
        row["locator"] = "file:b"
        returned = copy.deepcopy(moved)
        row = resolve(returned,"native-a")
        row["previous_locators"].append("file:b")
        row["locator"] = "file:a"
        self.assertEqual([],validate(returned,self.expected,SPEC,moved))
