"""Compatibility experiments only; the existing UID schema remains authoritative."""
import copy
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import jsonschema
import yaml

UID_PATTERN = r"^OIH-[0-9]{10}-[A-Z]+-[A-Z0-9]+-[A-Z0-9]+(?:-[A-Z0-9]+)*$"
STATUSES = ("active", "retired", "superseded", "rejected")


def generate_candidate_schema():
    """Generate, not persist, a LinkML candidate using local built-in types."""
    from linkml.generators.jsonschemagen import JsonSchemaGenerator

    # Required-but-nullable parent_uid and unique arrays are deliberate parity
    # probes. Do not patch generator output to conceal representation gaps.
    attributes = {
        "uid": {"range": "string", "required": True, "pattern": UID_PATTERN},
        "locator": {"range": "string", "required": True, "pattern": ".+"},
        "parent_uid": {"range": "string"},
        "aliases": {"range": "string", "required": True, "multivalued": True,
                    "pattern": ".+"},
        "status": {"range": "Lifecycle", "required": True},
        "previous_locators": {"range": "string", "required": True,
                              "multivalued": True, "pattern": ".+"},
    }
    model = {
        "id": "https://oih.invalid/pilot/identity",
        "name": "identity_pilot",
        "prefixes": {"oih": "https://oih.invalid/vocab/",
                     "linkml": "https://w3id.org/linkml/"},
        "default_prefix": "oih",
        "default_range": "string",
        "imports": ["linkml:types"],
        "enums": {"Lifecycle": {"permissible_values": {s: {} for s in STATUSES}}},
        "classes": {
            "IdentityLedger": {"tree_root": True, "attributes": {
                "schema_version": {"range": "integer", "required": True,
                                   "minimum_value": 1, "maximum_value": 1},
                "entries": {"range": "IdentityEntry", "required": True,
                            "multivalued": True, "inlined": True, "inlined_as_list": True},
            }},
            "IdentityEntry": {"attributes": attributes},
        },
    }
    with TemporaryDirectory() as directory:
        path = Path(directory) / "identity.yaml"
        path.write_text(yaml.safe_dump(model, sort_keys=False), encoding="utf-8")
        return json.loads(JsonSchemaGenerator(str(path), top_class="IdentityLedger").serialize())


def compare_schemas(canonical, candidate, ledger):
    """Report observed acceptance, not an assertion of full schema equivalence."""
    base = {"schema_version": 1, "entries": [{
        "uid": "OIH-0000000001-FLD-GLB-ROOT",
        "locator": "dir:.",
        "parent_uid": None,
        "aliases": [],
        "status": "active",
        "previous_locators": [],
    }]}
    # Probe nullability independently from field constraints. The non-null
    # child is a schema-only fixture; parent existence is a separate invariant
    # of the authoritative ledger validator.
    child = copy.deepcopy(base)
    child["entries"][0].update(uid="OIH-0000000002-FIL-GLB-EXAMPLE",
                               locator="file:example",
                               parent_uid=base["entries"][0]["uid"])
    cases = {"current_ledger": ledger, "valid_root": base, "valid_child": child}
    validators = [jsonschema.validators.validator_for(s)(s) for s in (canonical, candidate)]
    if not all(v.is_valid(child) for v in validators):
        raise ValueError("compatibility probes require a valid non-null child baseline")
    for name, field, value in (
        ("bad_uid", "uid", "not-a-uid"),
        ("bad_status", "status", "invented"),
        ("unknown_entry_field", "extra", "unexpected"),
        ("duplicate_aliases", "aliases", ["a", "a"]),
        ("empty_alias", "aliases", [""]),
    ):
        case = copy.deepcopy(child)
        case["entries"][0][field] = value
        cases[name] = case
    for name, field in (("missing_parent", "parent_uid"), ("missing_aliases", "aliases")):
        case = copy.deepcopy(child)
        del case["entries"][0][field]
        cases[name] = case
    cases["unknown_root_field"] = dict(child, extra="unexpected")
    cases["wrong_version"] = dict(child, schema_version=2)
    cases["empty_entries"] = dict(base, entries=[])
    return {name: dict(zip(("canonical", "candidate"),
                          (v.is_valid(value) for v in validators)))
            for name, value in cases.items()}


SHAPES = """
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix dct: <http://purl.org/dc/terms/> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix oih: <https://oih.invalid/vocab/> .

oih:IdentityShape a sh:NodeShape ;
  sh:targetClass oih:ManagedIdentity ;
  sh:nodeKind sh:IRI ;
  sh:property [
    sh:path dct:identifier ; sh:minCount 1 ; sh:maxCount 1 ;
    sh:datatype xsd:string ;
    sh:pattern "^OIH-[0-9]{10}-[A-Z]+-[A-Z0-9]+-[A-Z0-9]+(-[A-Z0-9]+)*$"
  ] ;
  sh:property [
    sh:path oih:status ; sh:minCount 1 ; sh:maxCount 1 ;
    sh:in ("active" "retired" "superseded" "rejected")
  ] ;
  sh:property [
    sh:path oih:objectType ; sh:minCount 1 ; sh:maxCount 1 ;
    sh:datatype xsd:string ; sh:pattern "^[A-Z]+$"
  ] ;
  sh:property [
    sh:path dct:isPartOf ; sh:maxCount 1 ;
    sh:nodeKind sh:IRI ; sh:class oih:ManagedIdentity
  ] ;
  sh:property [
    sh:path prov:wasDerivedFrom ; sh:minCount 1 ; sh:maxCount 1 ;
    sh:nodeKind sh:IRI ; sh:class prov:Entity
  ] .

oih:TaxonomyShape a sh:NodeShape ;
  sh:targetClass skos:Concept ;
  sh:property [
    sh:path skos:notation ; sh:minCount 1 ; sh:maxCount 1 ;
    sh:datatype xsd:string
  ] ;
  sh:property [
    sh:path skos:inScheme ; sh:minCount 1 ; sh:maxCount 1 ;
    sh:nodeKind sh:IRI ; sh:class skos:ConceptScheme
  ] .
"""


def check_graph(graph):
    """Validate locally generated RDF only; no inference, imports, JS or remote graph."""
    from pyshacl import validate
    from rdflib import Graph

    shapes = Graph().parse(data=SHAPES, format="turtle")
    conforms, _, _ = validate(graph, shacl_graph=shapes, inference="none",
                              do_owl_imports=False, advanced=False,
                              js=False, inplace=False)
    return conforms
