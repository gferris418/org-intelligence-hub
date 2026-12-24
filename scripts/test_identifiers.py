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


    def test_new_company_mnemonic_omits_repeated_type_and_scope(self):
        spec = {"types":["FLD","FIL","OWN"],"scopes":["GLB","BD"]}
        company = dict(FILE,type="OWN",scope="BD",
                       aliases=["OWN-BD-EXAMPLE"],mnemonic="OWN-BD-EXAMPLE")
        expected = dict(self.expected, **{"record:company":company})
        proposal = propose(self.ledger,expected,spec)
        self.assertEqual("OIH-0000000003-OWN-BD-EXAMPLE",
                         resolve(proposal,"OWN-BD-EXAMPLE")["uid"])
        self.assertEqual(self.ledger["entries"],proposal["entries"][:2])

    def test_new_buyer_and_product_mnemonics_omit_legacy_prefix(self):
        spec = {"types":["FLD","FIL","BUY","PRD"],"scopes":["GLB","BD","MAR"]}
        buyer = dict(FILE,type="BUY",scope="BD",aliases=["ENT-BUY-BD-EXAMPLE"],
                     mnemonic="ENT-BUY-BD-EXAMPLE")
        product = dict(FILE,type="PRD",scope="MAR",aliases=["PRD-MAR-EXAMPLE"],
                       mnemonic="PRD-MAR-EXAMPLE")
        expected = dict(self.expected, **{"record:buyer":buyer,"record:product":product})
        proposal = propose(self.ledger,expected,spec)
        self.assertEqual("OIH-0000000003-BUY-BD-EXAMPLE",
                         resolve(proposal,"ENT-BUY-BD-EXAMPLE")["uid"])
        self.assertEqual("OIH-0000000004-PRD-MAR-EXAMPLE",
                         resolve(proposal,"PRD-MAR-EXAMPLE")["uid"])

    def test_legacy_redundant_mnemonic_remains_immutable(self):
        spec = {"types":["FLD","FIL","OWN"],"scopes":["GLB","BD"]}
        company = dict(FILE,type="OWN",scope="BD",aliases=["OWN-BD-EXAMPLE"],
                       mnemonic="OWN-BD-EXAMPLE")
        expected = dict(self.expected, **{"record:company":company})
        legacy = copy.deepcopy(self.ledger)
        legacy["entries"].append(dict(uid="OIH-0000000003-OWN-BD-OWN-BD-EXAMPLE",
            locator="record:company",parent_uid=resolve(legacy,"dir:.")["uid"],
            aliases=["OWN-BD-EXAMPLE"],status="active",previous_locators=[]))
        self.assertEqual(legacy,propose(legacy,expected,spec))
        self.assertEqual([],validate(legacy,expected,spec,legacy))


class SemanticExportTests(unittest.TestCase):
    def test_projection_preserves_ids_and_parent_without_disclosing_raw_metadata(self):
        import scripts.validate_ids as ids
        self.assertTrue(hasattr(ids,"semantic_projection"),"semantic export not implemented")
        expected = {"dir:.":ROOT,"file:a":dict(FILE,aliases=["private-alias"],mnemonic="A")}
        ledger = propose(EMPTY,expected,SPEC)
        graph = ids.semantic_projection(ledger)
        self.assertEqual(ledger,propose(ledger,expected,SPEC))
        nodes = {n["@id"]:n for n in graph["@graph"]}
        root = resolve(ledger,"dir:.")
        child = resolve(ledger,"file:a")
        iri = "https://oih.invalid/id/" + child["uid"]
        self.assertEqual(child["uid"],nodes[iri]["dcterms:identifier"])
        self.assertEqual({"@id":"https://oih.invalid/id/"+root["uid"]},nodes[iri]["dcterms:isPartOf"])
        import json
        raw = json.dumps(graph)
        self.assertNotIn("private-alias",raw)
        self.assertNotIn("file:a",raw)
        self.assertIn("prov:wasDerivedFrom",nodes[iri])

    def test_taxonomy_mapping_and_no_semantic_claim_for_other_records(self):
        import scripts.validate_ids as ids
        self.assertTrue(hasattr(ids,"semantic_projection"),"semantic export not implemented")
        spec = {"types":["FLD","FIL","TAX"],"scopes":["GLB"]}
        tax = dict(FILE,type="TAX",aliases=["taxonomy:domains:maritime"],mnemonic="MARITIME")
        ledger = propose(EMPTY,{"dir:.":ROOT,"file:a":FILE,"record:tax":tax},spec)
        graph = ids.semantic_projection(ledger)
        nodes = {n["@id"]:n for n in graph["@graph"]}
        node = nodes["https://oih.invalid/id/"+resolve(ledger,"taxonomy:domains:maritime")["uid"]]
        self.assertIn("skos:Concept",node["@type"])
        self.assertEqual("maritime",node["skos:notation"])
        self.assertEqual({"@id":"https://oih.invalid/scheme/domains"},node["skos:inScheme"])
        self.assertNotIn("skos:Concept",nodes["https://oih.invalid/id/"+resolve(ledger,"file:a")["uid"]]["@type"])


    def test_rdflib_parses_projection_and_queries_parent(self):
        import json
        from rdflib import Graph, URIRef, Literal
        from rdflib.namespace import DCTERMS, RDF, SKOS
        from scripts.validate_ids import semantic_projection
        ledger = propose(EMPTY,{"dir:.":ROOT,"file:a":FILE},SPEC)
        projection = semantic_projection(ledger)
        self.assertEqual(projection,semantic_projection(ledger))
        graph = Graph().parse(data=json.dumps(projection),format="json-ld")
        root = URIRef("https://oih.invalid/id/"+resolve(ledger,"dir:.")["uid"])
        child = URIRef("https://oih.invalid/id/"+resolve(ledger,"file:a")["uid"])
        self.assertIn((child,DCTERMS.isPartOf,root),graph)
        self.assertIn((child,DCTERMS.identifier,Literal(resolve(ledger,"file:a")["uid"])),graph)
        rows = list(graph.query("SELECT ?child WHERE { ?child <http://purl.org/dc/terms/isPartOf> ?parent . }",
                                initBindings={"parent":root}))
        self.assertEqual([child],[row.child for row in rows])
        self.assertNotIn((child,RDF.type,SKOS.Concept),graph)
