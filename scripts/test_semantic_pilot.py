"""Isolated open-source semantic compatibility checks (not runtime tests)."""
import copy
import importlib
import json
import unittest

import jsonschema
from rdflib import Graph, Literal, Namespace, RDF, URIRef
from rdflib.namespace import DCTERMS, PROV
from scripts.validate_ids import ROOT, LEDGER, SCHEMA, load, semantic_projection


class SemanticCompatibilityPilot(unittest.TestCase):
    def pilot(self):
        self.assertIsNotNone(importlib.util.find_spec("scripts.semantic_pilot"),
                             "semantic compatibility pilot not implemented")
        return importlib.import_module("scripts.semantic_pilot")

    def test_linkml_candidate_schema_reports_compatibility(self):
        pilot = self.pilot()
        schema = load(ROOT, SCHEMA)
        candidate = pilot.generate_candidate_schema()
        self.assertIsInstance(candidate, dict)
        jsonschema.validators.validator_for(candidate).check_schema(candidate)
        report = pilot.compare_schemas(schema, candidate, load(ROOT, LEDGER))
        self.assertTrue(report["current_ledger"]["canonical"])
        self.assertTrue(report["valid_root"]["canonical"])
        self.assertEqual({"canonical": True, "candidate": True}, report["valid_child"])
        for name in ("bad_uid", "bad_status", "unknown_entry_field"):
            self.assertFalse(report[name]["canonical"])
            self.assertFalse(report[name]["candidate"], name)
        for name in ("current_ledger","valid_root","missing_parent","missing_aliases",
                     "duplicate_aliases","empty_alias","unknown_root_field","wrong_version"):
            self.assertIn("candidate", report[name])
        print("LINKML COMPATIBILITY (canonical/candidate): " + json.dumps(report, sort_keys=True))

    def test_field_probes_independent_of_null_parent(self):
        # Simulate a candidate that rejects null, but fails to enforce UID/status.
        # Its independent child probes must expose the weakened constraints.
        pilot = self.pilot()
        canonical = load(ROOT, SCHEMA)
        candidate = copy.deepcopy(canonical)
        fields = candidate["properties"]["entries"]["items"]["properties"]
        fields["parent_uid"] = {"type": "string"}
        fields["uid"].pop("pattern")
        fields["status"] = {"type": "string"}
        report = pilot.compare_schemas(canonical, candidate, load(ROOT, LEDGER))
        self.assertEqual({"canonical": True, "candidate": False}, report["valid_root"])
        self.assertEqual({"canonical": True, "candidate": True}, report["valid_child"])
        self.assertEqual({"canonical": False, "candidate": True}, report["bad_uid"])
        self.assertEqual({"canonical": False, "candidate": True}, report["bad_status"])

    def test_shacl_current_graph_and_negative_constraints(self):
        pilot = self.pilot()
        ledger = load(ROOT, LEDGER)
        graph = Graph().parse(data=json.dumps(semantic_projection(ledger)), format="json-ld")
        base = "https://oih.invalid/"
        vocab = Namespace(base + "vocab/")
        node = URIRef(base + "id/" + ledger["entries"][0]["uid"])
        before = set(graph)
        self.assertTrue(pilot.check_graph(graph))
        self.assertEqual(before,set(graph))
        for label, predicate, replacement in (
            ("missing-identifier", DCTERMS.identifier, None),
            ("invalid-status", vocab.status, Literal("invented")),
            ("dangling-parent", DCTERMS.isPartOf, URIRef(base+"id/missing")),
            ("missing-provenance", PROV.wasDerivedFrom, None),
            ("bad-identifier", DCTERMS.identifier, Literal("not-a-uid")),
        ):
            with self.subTest(case=label):
                bad = Graph()
                for triple in graph:
                    bad.add(triple)
                bad.remove((node,predicate,None))
                if replacement is not None:
                    bad.add((node,predicate,replacement))
                self.assertFalse(pilot.check_graph(bad), label)
