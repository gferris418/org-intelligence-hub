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


class NestedDiscoveryTests(unittest.TestCase):
    def setUp(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.spec = {"types":["FLD","FIL","WFL","TSK","AGT","OPP","DEC","PRJ","FCST","LL"],
                     "scopes":["GLB"],"logical_file_types":{},"component_equivalences":{},
                     "rules":[{"path":"catalog/capabilities.yaml","collection":"outcome_routes",
                               "key":"route_id","type":"WFL","alias":"outcome:"},
                              {"path":"catalog/capabilities.yaml","collection":"components",
                               "key":"id","type":"COMPONENT","alias":""},
                              {"path":"registry/projects.yaml","collection":"projects",
                               "key":"id","type":"PRJ","alias":""}]}

    def write(self, path, content):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(content, encoding="utf-8")

    def inventory(self):
        from scripts.validate_ids import discover
        return discover(self.root, self.spec,
                        [p.relative_to(self.root).as_posix() for p in self.root.rglob("*") if p.is_file()])

    def setup_catalog(self, steps):
        import yaml
        self.write("catalog/capabilities.yaml",yaml.safe_dump({
            "components":[{"id":"agent-example","kind":"ai_agent"}],
            "outcome_routes":[{"route_id":"sample","steps":steps}]}))
        self.write("registry/projects.yaml","projects: []\n")

    def test_step_uid_survives_reordering_and_action_edit(self):
        first = {"step":1,"step_id":"inspect","component_id":"agent-example","action":"Inspect"}
        second = {"step":2,"step_id":"summarize","component_id":"agent-example","action":"Summarize"}
        self.setup_catalog([first, second])
        found = self.inventory()
        ledger = propose(EMPTY,found,self.spec)
        row = resolve(ledger,"outcome-step:sample:inspect")
        self.assertEqual("TSK",row["uid"].split("-")[2])
        self.assertEqual(resolve(ledger,"outcome:sample")["uid"],row["parent_uid"])
        self.setup_catalog([dict(second,step=1),dict(first,step=2,action="Review evidence")])
        self.assertEqual(ledger,propose(ledger,self.inventory(),self.spec))

    def test_step_requires_explicit_stable_key(self):
        self.setup_catalog([{"step":1,"component_id":"agent-example"}])
        with self.assertRaisesRegex(ValueError,"step_id"):
            self.inventory()

    def test_duplicate_step_key_rejected(self):
        first = {"step":1,"step_id":"inspect","component_id":"agent-example"}
        self.setup_catalog([first,dict(first,step=2)])
        with self.assertRaisesRegex(ValueError,"duplicate"):
            self.inventory()

    def test_unknown_step_component_rejected(self):
        self.setup_catalog([{"step":1,"step_id":"inspect","component_id":"agent-missing"}])
        with self.assertRaisesRegex(ValueError,"component"):
            self.inventory()

    def test_register_records_and_project_plan_share_identity(self):
        self.setup_catalog([])
        self.write("registry/projects.yaml","projects:\n- id: PRJ-2026-001\n")
        self.write("registers/projects/PRJ-2026-001/plan.md","---\nid: PRJ-2026-001\n---\n# Plan\n")
        for folder, key, identifier in [("opportunities","id","OPP-2026-001"),
                                         ("decisions","id","DEC-2026-001"),
                                         ("forecasts","forecast_id","FCST-2026-0001")]:
            self.write(f"registers/{folder}/{identifier}.md",f"---\n{key}: {identifier}\n---\n# Record\n")
        ledger = propose(EMPTY,self.inventory(),self.spec)
        for identifier,kind in [("OPP-2026-001","OPP"),("DEC-2026-001","DEC"),
                                ("FCST-2026-0001","FCST"),("PRJ-2026-001","PRJ")]:
            self.assertEqual(kind,resolve(ledger,identifier)["uid"].split("-")[2])
        self.assertEqual(resolve(ledger,"PRJ-2026-001"),resolve(ledger,"project-plan:PRJ-2026-001"))
        self.assertEqual(1,sum(row["uid"].split("-")[2]=="PRJ" for row in ledger["entries"]))

    def test_register_filename_and_frontmatter_must_match(self):
        self.setup_catalog([])
        self.write("registers/opportunities/OPP-2026-001.md","---\nid: OPP-2026-002\n---\n")
        with self.assertRaisesRegex(ValueError,"identifier"):
            self.inventory()

    def test_project_plan_requires_master_identity(self):
        self.setup_catalog([])
        self.write("registers/projects/PRJ-2026-001/plan.md","---\nid: PRJ-2026-001\n---\n")
        with self.assertRaisesRegex(ValueError,"project"):
            self.inventory()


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


    def test_semantic_projection_of_current_repository_preserves_every_uid(self):
        import json
        from rdflib import Graph, URIRef, Literal
        from rdflib.namespace import DCTERMS, RDF
        from scripts.validate_ids import ROOT, LEDGER, load, semantic_projection
        ledger = load(ROOT, LEDGER)
        graph = Graph().parse(data=json.dumps(semantic_projection(ledger)), format="json-ld")
        base = "https://oih.invalid/"
        identity_type = URIRef(base + "vocab/ManagedIdentity")
        expected = {URIRef(base + "id/" + row["uid"]) for row in ledger["entries"]}
        self.assertEqual(expected, set(graph.subjects(RDF.type, identity_type)))
        for row in ledger["entries"]:
            node = URIRef(base + "id/" + row["uid"])
            self.assertIn((node, DCTERMS.identifier, Literal(row["uid"])), graph)
            if row["parent_uid"] is not None:
                self.assertIn((node, DCTERMS.isPartOf,
                               URIRef(base + "id/" + row["parent_uid"])), graph)


class ManagedSubresourceTests(NestedDiscoveryTests):
    def test_tender_lots_keep_uid_when_reordered(self):
        self.setup_catalog([])
        self.spec["types"] += ["LOT"]
        path = "registers/opportunities/OPP-2026-001.md"
        self.write(path, "---\nid: OPP-2026-001\nlots:\n- lot_id: radar\n  lot_no: 1\n- lot_id: service\n  lot_no: 2\n---\n")
        ledger = propose(EMPTY,self.inventory(),self.spec)
        lot = resolve(ledger,"lot:OPP-2026-001:radar")
        self.assertEqual(resolve(ledger,"OPP-2026-001")["uid"],lot["parent_uid"])
        self.write(path, "---\nid: OPP-2026-001\nlots:\n- lot_id: service\n  lot_no: 1\n- lot_id: radar\n  lot_no: 2\n---\n")
        self.assertEqual(ledger,propose(ledger,self.inventory(),self.spec))

    def test_lot_without_stable_key_rejected(self):
        self.setup_catalog([])
        self.write("registers/opportunities/OPP-2026-001.md","---\nid: OPP-2026-001\nlots:\n- lot_no: 1\n---\n")
        with self.assertRaisesRegex(ValueError,"lot_id"):
            self.inventory()

    def test_duplicate_evidence_key_rejected(self):
        self.setup_catalog([])
        self.write("registers/decisions/DEC-2026-001.md","---\nid: DEC-2026-001\nevidence:\n- evidence_id: source-a\n- evidence_id: source-a\n---\n")
        with self.assertRaisesRegex(ValueError,"duplicate"):
            self.inventory()

    def test_project_deliverable_parent_and_safe_evidence_metadata(self):
        self.setup_catalog([])
        self.spec["types"] += ["DLV","EVD"]
        self.write("registry/projects.yaml","projects:\n- id: PRJ-2026-001\n")
        self.write("registers/projects/PRJ-2026-001/plan.md","---\nid: PRJ-2026-001\ndeliverables:\n- deliverable_id: acceptance\n  title: example\n---\n")
        self.write("registers/decisions/DEC-2026-001.md","---\nid: DEC-2026-001\nevidence:\n- evidence_id: source-a\n  source: private-example-pointer\n---\n")
        ledger = propose(EMPTY,self.inventory(),self.spec)
        self.assertEqual(resolve(ledger,"PRJ-2026-001")["uid"],resolve(ledger,"deliverable:PRJ-2026-001:acceptance")["parent_uid"])
        self.assertEqual(resolve(ledger,"DEC-2026-001")["uid"],resolve(ledger,"evidence:DEC-2026-001:source-a")["parent_uid"])
        import json
        self.assertNotIn("private-example-pointer",json.dumps(ledger))

    def test_domain_pack_uses_existing_logical_identity(self):
        self.setup_catalog([])
        self.spec["types"] += ["KNW"]
        self.spec["logical_file_types"]["knowledge"] = "KNW"
        self.write("knowledge/domains/starter.md","# Pack\n\nPack ID: \x60example-pack\x60\n")
        ledger = propose(EMPTY,self.inventory(),self.spec)
        self.assertEqual(resolve(ledger,"domain-pack:example-pack"),resolve(ledger,"logical:knowledge/domains/starter.md"))

    def test_topology_records_have_stable_ids(self):
        self.setup_catalog([])
        self.spec["types"] += ["PORT","INS","BND"]
        self.spec["rules"] += [{"path":"catalog/port-adapters.yaml","collection":"ports","key":"port_id","type":"PORT","alias":""}]
        self.write("catalog/port-adapters.yaml","ports:\n- port_id: PORT-FILES\nbinding_topology:\n  instances:\n  - instance_id: INST-FILES-SHARED\n    port_id: PORT-FILES\n  bindings:\n  - binding_id: BIND-FILES-DEFAULT\n    instance_id: INST-FILES-SHARED\n    port_id: PORT-FILES\n")
        ledger = propose(EMPTY,self.inventory(),self.spec)
        instance = resolve(ledger,"INST-FILES-SHARED")
        self.assertEqual(resolve(ledger,"PORT-FILES")["uid"],instance["parent_uid"])
        self.assertEqual(instance["uid"],resolve(ledger,"BIND-FILES-DEFAULT")["parent_uid"])
