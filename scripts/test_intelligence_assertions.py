import importlib.util
import unittest

KINDS = {'org': 'organization', 'person': 'person', 'post': 'position',
         'unit': 'unit', 'maritime': 'domain', 'garments': 'industry', 'function': 'function'}


def fact(predicate='sector_participation', subject='org', target='maritime', **details):
    return dict(subject_uid=subject, predicate=predicate, object_uid=target,
                qualifiers=details, jurisdiction_ref='fixture jurisdiction',
                valid_from='2021-01-01', valid_to=None, end_state='unknown',
                recorded_at='2026-12-25T00:00:00Z', status='confirmed',
                evidence=[dict(source_ref='fixture official record', captured_at='2026-12-24T00:00:00Z', provenance_tier='verified')])


class IntelligenceTests(unittest.TestCase):
    def validate(self, row):
        self.assertIsNotNone(importlib.util.find_spec('scripts.intelligence_assertions'), 'typed assertion validator missing')
        from scripts.intelligence_assertions import validate_assertion
        return validate_assertion(row, KINDS)

    def test_sector_participation_is_not_a_mandate(self):
        self.assertEqual([], self.validate(fact(participation='operator')))
        self.assertTrue(self.validate(fact('government_mandate', target='maritime', participation='operator')))

    def test_mandate_needs_basis_and_function(self):
        row = fact('government_mandate', target='garments', mandate_kind='regulation', legal_basis_ref='fixture law', function_uid='function')
        self.assertEqual([], self.validate(row))
        del row['qualifiers']['legal_basis_ref']
        self.assertTrue(self.validate(row))

    def test_appointment_requires_person_and_post(self):
        self.assertEqual([], self.validate(fact('appointment', 'person', 'post', appointment_kind='substantive')))
        self.assertTrue(self.validate(fact('appointment', 'org', 'post', appointment_kind='acting')))
        self.assertTrue(self.validate(fact('appointment', 'person', 'org', appointment_kind='acting')))

    def test_unknown_end_not_ongoing(self):
        row = fact(participation='supplier')
        row['end_state'] = 'ongoing'
        self.assertTrue(self.validate(row))
        row['ongoing_checked_on'] = '2026-12-24'
        self.assertEqual([], self.validate(row))

    def test_invalid_interval_and_missing_source(self):
        row = fact(participation='operator')
        row.update(valid_to='2020-01-01', end_state='ended')
        self.assertTrue(self.validate(row))
        row = fact(participation='operator')
        row['evidence'] = []
        self.assertTrue(self.validate(row))

    def test_unresolved_and_unverified_confirmed(self):
        self.assertTrue(self.validate(fact(target='missing', participation='operator')))
        row = fact(participation='operator')
        row['evidence'][0]['provenance_tier'] = 'reported'
        self.assertTrue(self.validate(row))

    def test_occupation_is_not_an_appointment(self):
        self.assertEqual([], self.validate(fact('professional_function', 'person', 'function')))
        self.assertTrue(self.validate(fact('professional_function', 'person', 'post')))

    def test_unknown_start_can_be_recorded(self):
        row = fact(participation='operator')
        row['valid_from'] = None
        self.assertEqual([], self.validate(row))

    def test_capture_cannot_follow_recording(self):
        row = fact(participation='operator')
        row['evidence'][0]['captured_at'] = '2026-12-26T00:00:00Z'
        self.assertTrue(self.validate(row))

    def test_bad_qualifier_and_timestamp_are_rejected_without_optional_checkers(self):
        from unittest.mock import patch
        import jsonschema
        with patch.dict(jsonschema.FormatChecker.checkers, {}, clear=True):
            row = fact(participation='operator')
            row['recorded_at'] = '2026-12-25'
            self.assertTrue(self.validate(row))
            row = fact('government_mandate', target='garments', mandate_kind='regulation', legal_basis_ref='fixture law', function_uid=[])
            self.assertTrue(self.validate(row))


class PersistentAssertionTests(unittest.TestCase):
    def setUp(self):
        from copy import deepcopy
        self.deepcopy = deepcopy
        self.sources = [dict(id="SRC-TEST", url="https://example.org/law", title="Synthetic law",
                             publisher="Fixture", source_date=None, date_kind="unknown")]
        row = fact(participation="operator")
        row["jurisdiction_ref"] = "BD"
        row["evidence"][0]["source_ref"] = "uid-source"
        fields = ("subject_uid", "predicate", "object_uid", "qualifiers", "jurisdiction_ref")
        self.data = dict(schema_version=1, sources=self.sources,
            assertions=[dict(id="AST-TEST", **{k:row[k] for k in fields})],
            revisions=[dict(id="ARV-TEST-1", assertion_id="AST-TEST", revision_no=1,
                            **{k:v for k,v in row.items() if k not in fields})])
        self.ledger = {"entries": [
            dict(uid=uid, locator="record:catalog/intelligence-assertions.json#" + group + "/" + key,
                 aliases=[key], status="active")
            for group,key,uid in [("sources","SRC-TEST","uid-source"),
                                  ("assertions","AST-TEST","uid-assertion"),
                                  ("revisions","ARV-TEST-1","uid-revision")]]}

    def validate(self, data=None, previous=None):
        from scripts.intelligence_assertions import validate_assertion_registry
        return validate_assertion_registry(self.data if data is None else data, self.ledger, KINDS, previous)

    def test_registry_requires_exact_source_and_revision_uid(self):
        self.assertEqual([], self.validate())
        bad = self.deepcopy(self.data)
        bad["revisions"][0]["evidence"][0]["source_ref"] = "https://unregistered.example"
        self.assertTrue(self.validate(bad))
        bad = self.deepcopy(self.data)
        bad["revisions"][0]["id"] = "ARV-NOT-REGISTERED"
        self.assertTrue(self.validate(bad))

    def test_history_is_append_only_and_revisions_are_contiguous(self):
        bad = self.deepcopy(self.data)
        bad["assertions"][0]["object_uid"] = "garments"
        self.assertTrue(self.validate(bad, self.data))
        bad = self.deepcopy(self.data)
        bad["revisions"][0]["revision_no"] = 2
        self.assertTrue(self.validate(bad))
        bad = self.deepcopy(self.data)
        bad["revisions"][0]["status"] = "candidate"
        self.assertTrue(self.validate(bad, self.data))

    def test_known_at_selects_latest_revision_and_excludes_retraction(self):
        from scripts.intelligence_assertions import assertions_as_of
        newer = dict(self.data["revisions"][0], id="ARV-TEST-2", revision_no=2,
                     status="retracted", recorded_at="2026-12-26T00:00:00Z")
        self.data["revisions"].append(newer)
        self.assertEqual(1, len(assertions_as_of(self.data, "2026-12-25T01:00:00Z")))
        self.assertEqual([], assertions_as_of(self.data, "2026-12-27T00:00:00Z"))

    def test_valid_on_preserves_unknown_without_claiming_current(self):
        from scripts.intelligence_assertions import assertions_as_of
        results = assertions_as_of(self.data, "2026-12-25T01:00:00Z", valid_on="2026-12-25",
                                   object_uid="maritime")
        self.assertEqual("uncertain", results[0]["temporal_status"])
        self.assertEqual([], assertions_as_of(self.data, "2026-12-25T01:00:00Z", valid_on="2020-01-01"))

    def test_appointment_is_not_duplicated_in_assertion_store(self):
        bad = self.deepcopy(self.data)
        bad["assertions"][0].update(predicate="appointment", subject_uid="person",
                                    object_uid="post", qualifiers={"appointment_kind":"substantive"})
        self.assertTrue(self.validate(bad))


class ClassificationReferenceTests(unittest.TestCase):
    def test_exact_edition_code_lookup(self):
        from scripts.intelligence_assertions import classification_reference, load_reference_codes, ROOT
        references = load_reference_codes(ROOT)
        self.assertEqual("Manufacture of wearing apparel",
                         classification_reference(references, "ISIC_REV5", "14")["label"])
        self.assertEqual("Ships' Deck Officers and Pilots",
                         classification_reference(references, "ISCO_08", "3152")["label"])
        self.assertEqual("Water transport",
                         classification_reference(references, "COFOG_1999", "04.5.2")["label"])
        for edition, code in (("ISIC_REV4", "14"), ("ISIC_REV5", "9999"),
                              ("COFOG_1999", "4.5.2"), ("ISCO_08", "315")):
            with self.assertRaises(ValueError):
                classification_reference(references, edition, code)

    def test_complete_top_level_classification_coverage(self):
        from scripts.intelligence_assertions import ROOT, load_reference_codes
        references = load_reference_codes(ROOT)
        for edition, level, expected in (
            ("ISIC_REV5", "section", set("ABCDEFGHIJKLMNOPQRSTUV")),
            ("ISCO_08", "major_group", set("0123456789")),
            ("COFOG_1999", "division", {f"{i:02d}" for i in range(1, 11)}),
        ):
            self.assertEqual(expected, {code for (scheme, code), row in references.items()
                                        if scheme == edition and row["level"] == level})

    def test_maritime_participation_separate_from_mandates(self):
        import json
        from scripts.intelligence_assertions import ROOT, assertions_as_of
        data = json.loads((ROOT / "catalog/intelligence-assertions.json").read_text())
        ledger = json.loads((ROOT / "registry/identifiers.json").read_text())
        object_uid = next(r["uid"] for r in ledger["entries"]
                          if r["locator"] == "record:registry/taxonomy.yaml#sectors/maritime")
        rows = assertions_as_of(data, "2026-12-26T00:00:00Z", object_uid=object_uid,
                                predicate="sector_participation", jurisdiction_ref="BD",
                                valid_on="2026-12-25")
        self.assertTrue({"regulator", "operator", "service_provider"} <=
                        {r["assertion"]["qualifiers"]["participation"] for r in rows})
        self.assertTrue(all(r["temporal_status"] == "uncertain" for r in rows))

    def test_classification_dimensions_cannot_be_interchanged(self):
        from scripts.intelligence_assertions import validate_assertion
        kinds = dict(KINDS, activity="economic_activity_code", occupation="occupation_code",
                     purpose="government_function_code")
        self.assertEqual([], validate_assertion(fact("economic_activity", target="activity",
                                                      activity_role="primary"), kinds))
        self.assertTrue(validate_assertion(fact("economic_activity", target="purpose",
                                                activity_role="primary"), kinds))
        self.assertEqual([], validate_assertion(fact("occupation_classification", "person",
                                                      "occupation"), kinds))
        self.assertTrue(validate_assertion(fact("occupation_classification", "org",
                                                "occupation"), kinds))
        self.assertEqual([], validate_assertion(fact("government_function_classification",
                                                      target="purpose"), kinds))
        self.assertTrue(validate_assertion(fact("government_function_classification",
                                                target="activity"), kinds))

    def test_registry_contains_source_backed_garment_mandates(self):
        import json
        from scripts.intelligence_assertions import ROOT, assertions_as_of, load_kinds
        data = json.loads((ROOT / "catalog/intelligence-assertions.json").read_text())
        ledger = json.loads((ROOT / "registry/identifiers.json").read_text())
        object_uid = next(r["uid"] for r in ledger["entries"]
                          if r["locator"] == "record:registry/taxonomy.yaml#industries/garment-manufacturing")
        rows = assertions_as_of(data, "2026-12-26T00:00:00Z", object_uid=object_uid,
                               predicate="government_mandate", jurisdiction_ref="BD")
        self.assertGreaterEqual(len(rows), 2)
        self.assertTrue(all(load_kinds(ROOT)[r["assertion"]["subject_uid"]] == "organization" for r in rows))
        self.assertTrue({"inspection", "administration"} <= {r["assertion"]["qualifiers"]["mandate_kind"] for r in rows})


class KnowledgeProjectionTests(unittest.TestCase):
    def test_export_is_deterministic_and_source_linked(self):
        from scripts.intelligence_assertions import ROOT, knowledge_projection
        p = knowledge_projection(ROOT)
        self.assertEqual(p, knowledge_projection(ROOT))
        self.assertFalse(p["writes_performed"])
        self.assertEqual("review_required", p["status"])
        rows = p["records"]
        for table in p["insert_order"]:
            self.assertEqual(len(rows[table]), p["counts"][table])
        self.assertGreaterEqual(len(rows["sources"]), 9)
        self.assertGreaterEqual(len(rows["reference_codes"]), 8)
        self.assertGreaterEqual(len(rows["assertions"]), 5)
        objects = {r["uid"]: r for r in rows["objects"]}
        sources = {r["source_uid"] for r in rows["sources"]}
        for r in rows["assertions"]:
            self.assertIn(r["subject_uid"], objects)
            self.assertIn(r["object_uid"], objects)
        for r in rows["revision_evidence"]:
            self.assertIn(r["source_uid"], sources)
        people = [r for r in rows["objects"] if r["kind"] == "person" and r["label"]]
        self.assertIn("Asaduzzaman Khan", [r["label"] for r in people])
        self.assertTrue(all(r["label_source_uid"] in sources for r in people))
        self.assertTrue(all(r["node_uid"] == r["uid"] for r in people))
        self.assertTrue(all(r["label"] is None for r in rows["objects"]
                           if r["source_locator"].startswith("record:registry/people.yaml#")))
        self.assertEqual(len(objects), len(rows["objects"]))


    def test_materialization_sql_encodes_exact_plans(self):
        import base64
        import json
        import re
        from scripts.intelligence_assertions import ROOT, materialization_sql, knowledge_projection
        sql = materialization_sql(ROOT)
        self.assertEqual(sql, materialization_sql(ROOT))
        self.assertTrue(sql.startswith("SELECT oih_knowledge.materialize_snapshot("))
        self.assertTrue(sql.endswith(");"))
        parts = re.findall(r"decode\('([A-Za-z0-9+/=]+)','base64'\)", sql)
        self.assertEqual(2, len(parts))
        context, knowledge = [json.loads(base64.b64decode(x)) for x in parts]
        self.assertFalse(context["writes_performed"])
        self.assertEqual(knowledge_projection(ROOT), knowledge)
        self.assertEqual(context["plan_sha256"], knowledge["context_plan_sha256"])


class ClassificationStagingTests(unittest.TestCase):
    def test_preserves_leading_zeroes_and_hierarchy(self):
        from scripts.intelligence_assertions import parse_classification_csv
        rows = parse_classification_csv(
            "code,label,level,parent_code\n01,General public services,division,\n"
            "01.1,Executive affairs,group,01\n01.1.1,Executive organs,class,01.1\n",
            "COFOG_1999")
        self.assertEqual(["01", "01.1", "01.1.1"], [r["code"] for r in rows])
        self.assertEqual("01.1", rows[-1]["parent_code"])

    def test_rejects_orphans_duplicates_wrong_levels_and_wrong_prefixes(self):
        from scripts.intelligence_assertions import parse_classification_csv
        header = "code,label,level,parent_code\n"
        root = "01,General public services,division,\n"
        for text in (
            root + "01.1,Executive affairs,group,02\n",
            root + root,
            root + "1.1,Executive affairs,group,01\n",
            root + "01.1,Executive affairs,class,01\n",
            root + "02,Defence,division,\n02.1,Military defence,group,01\n",
        ):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_classification_csv(header + text, "COFOG_1999")

    def test_incomplete_publisher_dataset_is_not_staged(self):
        from scripts.intelligence_assertions import stage_classification, ROOT
        with self.assertRaisesRegex(ValueError, "coverage"):
            stage_classification(ROOT, "COFOG_1999",
                b"code,label,level,parent_code\n01,General public services,division,\n",
                b"raw fixture", "https://unstats.un.org/fixture", "2026-12-25")

    def test_reconciliation_preserves_existing_records_and_reports_conflicts(self):
        from scripts.intelligence_assertions import reconcile_classification_rows
        existing = [{"id":"ISCO_08:1", "standard_code":"ISCO_08", "code":"1",
                     "level":"major_group", "label":"Managers", "standard_uid":"std",
                     "verified_on":"2026-12-24", "source_url":"https://example.org/old"}]
        proposed = [
            {"code":"1","label":"Managers (changed)","level":"major_group","parent_code":None},
            {"code":"11","label":"Chief executives","level":"sub_major_group","parent_code":"1"}]
        result = reconcile_classification_rows(existing, proposed, "ISCO_08", "std",
                                                "https://example.org/new", "2026-12-25")
        self.assertEqual(existing, result["codes"][:1])
        self.assertEqual("11", result["codes"][1]["code"])
        self.assertEqual("1", result["conflicts"][0]["code"])
        self.assertEqual("Managers", result["conflicts"][0]["existing_label"])
        self.assertEqual([], result["missing_existing_codes"])


    def test_complete_synthetic_hierarchy_stages_without_writes(self):
        import csv
        import io
        import hashlib
        from scripts.intelligence_assertions import stage_classification, load_reference_codes, ROOT
        refs = load_reference_codes(ROOT)
        out = io.StringIO(newline="")
        writer = csv.writer(out)
        writer.writerow(["code", "label", "level", "parent_code"])
        groups = []
        def add(code, level, parent):
            existing = refs.get(("COFOG_1999", code))
            writer.writerow([code, existing["label"] if existing else "Synthetic " + code, level, parent])
        for i in range(1, 11):
            division = f"{i:02d}"
            add(division, "division", "")
            for j in range(1, 8 if i < 10 else 7):
                group = f"{division}.{j}"
                groups.append(group)
                add(group, "group", division)
        self.assertEqual(69, len(groups))
        for i, group in enumerate(groups):
            add(group + ".1", "class", group)
            if i < 40 or group == "04.5":
                # Ensure the pre-existing 04.5.2 is present, even if its rank
                # moves in a future fixture change; group 04.5 is within first 40.
                if i < 40:
                    add(group + ".2", "class", group)
        raw = b"synthetic publisher fixture, not real data"
        normalized = out.getvalue().encode("utf-8")
        result = stage_classification(ROOT, "COFOG_1999", normalized, raw,
                                      "https://example.org/fixture.csv", "2026-12-25")
        self.assertEqual({"division":10, "group":69, "class":109}, result["coverage"])
        self.assertEqual(hashlib.sha256(raw).hexdigest(), result["publisher_sha256"])
        self.assertEqual(hashlib.sha256(normalized).hexdigest(), result["normalized_sha256"])
        self.assertEqual([], result["missing_existing_codes"])
        self.assertEqual([], result["conflicts"])
        self.assertFalse(result["writes_performed"])
        self.assertEqual(188, len(result["hierarchy"]))
        self.assertEqual("review_required", result["status"])

    def test_complete_isco08_hierarchy_stages_without_writes(self):
        import csv
        import io
        from scripts.intelligence_assertions import stage_classification, load_reference_codes, ROOT
        # Synthetic codes and labels exercise the published level totals, not
        # a claim that the generated hierarchy is the official ILO dataset.
        refs = load_reference_codes(ROOT)
        rows = []
        def add(code, level, parent):
            prior = refs.get(("ISCO_08", code))
            rows.append((code, prior["label"] if prior else "Synthetic " + code, level, parent))

        subgroups = []
        for i in range(10):
            major = str(i)
            add(major, "major_group", "")
            for j in range(5 if i < 3 else 4):
                subgroup = major + str(j)
                add(subgroup, "sub_major_group", major)
                subgroups.append(subgroup)
        minors = []
        for i, subgroup in enumerate(subgroups):
            for j in ((0, 1, 5, 6) if i == 0 else (0, 1, 5)):
                minor = subgroup + str(j)
                add(minor, "minor_group", subgroup)
                minors.append(minor)
        for i, minor in enumerate(minors):
            for j in range(1, 5 if i < 46 else 4):
                add(minor + str(j), "unit_group", minor)

        def normalized(data):
            output = io.StringIO(newline="")
            writer = csv.writer(output)
            writer.writerow(["code", "label", "level", "parent_code"])
            writer.writerows(data)
            return output.getvalue().encode("utf-8")

        expected = {"major_group": 10, "sub_major_group": 43,
                    "minor_group": 130, "unit_group": 436}
        result = stage_classification(ROOT, "ISCO_08", normalized(rows),
                                      b"synthetic fixture", "https://example.org/fixture.csv", "2026-12-25")
        self.assertEqual(expected, result["coverage"])
        self.assertEqual(expected, result["expected_coverage"])
        self.assertEqual([], result["missing_existing_codes"])
        self.assertEqual([], result["conflicts"])
        self.assertFalse(result["writes_performed"])
        self.assertEqual("review_required", result["status"])
        with self.assertRaisesRegex(ValueError, "coverage"):
            stage_classification(ROOT, "ISCO_08", normalized(rows[:-1]),
                                 b"synthetic fixture", "https://example.org/fixture.csv", "2026-12-25")

