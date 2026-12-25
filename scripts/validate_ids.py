#!/usr/bin/env python3
"""Discover, propose, validate and resolve universal serial identifiers."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parent.parent
LEDGER = "registry/identifiers.json"
SPEC = "catalog/identifier-types.yaml"
SCHEMA = "schemas/identifier.schema.json"
UID = re.compile(r"^OIH-([0-9]{10})-([A-Z]+)-([A-Z0-9]+)-[A-Z0-9]+(?:-[A-Z0-9]+)*$")


def load(root, path):
    return json.loads((root / path).read_text(encoding="utf-8"))


def discover(root, spec, paths=None):
    if paths is None:
        paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode().split("\0")
    paths = sorted(set(paths) - {""})
    found = {}

    def add(loc, kind, parent=None, aliases=(), mnemonic=None, scope="GLB"):
        if loc in found:
            raise ValueError(f"duplicate discovered locator: {loc}")
        found[loc] = dict(type=kind, scope=scope, parent=parent,
                          aliases=sorted(set(aliases)), mnemonic=mnemonic or loc)

    add("dir:.", "FLD", mnemonic="ROOT")
    folders = {str(q) for p in paths for q in PurePosixPath(p).parents if str(q) != "."}
    for d in sorted(folders):
        add("dir:" + d, "FLD", "dir:" + str(PurePosixPath(d).parent), mnemonic=d)
    for p in paths:
        pp = PurePosixPath(p)
        add("file:" + p, "FIL", "dir:" + str(pp.parent), mnemonic=p)
        parts, stem = pp.parts, pp.stem
        if len(parts) == 3 and parts[0] == "skills" and parts[2] == "SKILL.md":
            add("logical:" + p, "SKL", "file:" + p, ["skill-" + parts[1]], parts[1])
        elif len(parts) == 2 and parts[0] == "personas" and stem != "README":
            add("logical:" + p, "PSN", "file:" + p, ["persona-" + stem], stem)
        elif p.startswith(".github/workflows/"):
            add("logical:" + p, "WFL", "file:" + p, mnemonic=stem)
        elif p.startswith("evals/cases/") and p.endswith("/case.md"):
            add("logical:" + p, "TST", "file:" + p, mnemonic=parts[-2])
        elif parts[0] in spec["logical_file_types"] and stem != "README":
            kind = spec["logical_file_types"][parts[0]]
            if parts[0] == "scripts" and stem.startswith("test_"):
                kind = "TST"
            add("logical:" + p, kind, "file:" + p, mnemonic=p)
    docs = {}
    for rule in spec["rules"]:
        p, collection, field = rule["path"], rule["collection"], rule["key"]
        if p not in paths:
            raise ValueError(f"untracked identity source: {p}")
        if p not in docs:
            docs[p] = yaml.safe_load((root / p).read_text(encoding="utf-8"))
        rows = docs[p]
        for part in collection.split("/"):
            rows = rows[part]
        if not isinstance(rows, list):
            raise ValueError(f"identity collection must be list: {p}#{collection}")
        for row in rows:
            if not isinstance(row, dict) or row.get(field) is None:
                raise ValueError(f"missing {field} in {p}#{collection}")
            key = str(row[field])
            loc = f"record:{p}#{collection}/{key}"
            alias, kind = rule["alias"] + key, rule["type"]
            if kind == "COMPONENT":
                equivalent = spec["component_equivalences"].get(key)
                if key.startswith(("skill-", "persona-")):
                    equivalent = key
                if equivalent:
                    matches = [x for x in found.values() if equivalent in x["aliases"]]
                    if len(matches) != 1:
                        raise ValueError(f"unresolved component {key}")
                    matches[0]["aliases"] = sorted(set(matches[0]["aliases"] + [key]))
                    continue
                kind = {"ai_agent":"AGT", "platform":"PLT", "application":"TOL",
                        "tool":"TOL", "connector_plugin":"CON", "skill":"SKL",
                        "persona":"PSN"}[row["kind"]]
            match = re.match(r"^(?:OWN|ENT-BUY|ENT-SUP|PER|PRD)-([A-Z0-9]+)-", key)
            add(loc, kind, "file:" + p, [alias], "PERSON" if kind == "PER" else alias,
                match.group(1) if match else "GLB")
    # Instance identities and binding identities are distinct from the port
    # definition and from the referenced adapter/provider.
    topology = docs.get("catalog/port-adapters.yaml", {}).get("binding_topology", {})
    port_file = "file:catalog/port-adapters.yaml"
    port_prefix = "record:catalog/port-adapters.yaml#ports/"
    instance_prefix = "record:catalog/port-adapters.yaml#binding_topology/instances/"
    instances = {}
    for row in topology.get("instances", []):
        key = row.get("instance_id")
        if not isinstance(key, str) or not re.fullmatch(r"INST-[A-Z0-9]+(?:-[A-Z0-9]+)*", key):
            raise ValueError("invalid or missing instance_id")
        port = row.get("port_id")
        parent = port_prefix + port if port else port_file
        if parent not in found:
            raise ValueError(f"unknown instance port: {key}")
        add(instance_prefix + key, "INS", parent, [key], key)
        instances[key] = row
    for row in topology.get("bindings", []):
        key = row.get("binding_id")
        if not isinstance(key, str) or not re.fullmatch(r"BIND-[A-Z0-9]+(?:-[A-Z0-9]+)*", key):
            raise ValueError("invalid or missing binding_id")
        instance = row.get("instance_id")
        if instance not in instances:
            raise ValueError(f"unknown binding instance: {key}")
        if any(row.get(field) != instances[instance].get(field)
               for field in ("port_id", "capability")):
            raise ValueError(f"binding scope differs from instance: {key}")
        add("record:catalog/port-adapters.yaml#binding_topology/bindings/" + key,
            "BND", instance_prefix + instance, [key], key)

    # A pack's explicit native key aliases its existing logical identity.
    # Folder README packs have a logical UID as well as the physical file UID.
    pack_keys = set()
    for path in paths:
        parts = PurePosixPath(path).parts
        if parts[:2] != ("knowledge", "domains"):
            continue
        if not ((len(parts) == 3 and parts[2].endswith(".md") and parts[2] != "README.md")
                or (len(parts) == 4 and parts[3] == "README.md")):
            continue
        content = (root / path).read_text(encoding="utf-8")
        keys = re.findall(r"(?m)^Pack ID: \x60([a-z0-9]+(?:-[a-z0-9]+)*)\x60", content)
        if len(keys) != 1:
            raise ValueError(f"missing or ambiguous Pack ID: {path}")
        key = keys[0]
        if key in pack_keys:
            raise ValueError(f"duplicate Pack ID: {key}")
        pack_keys.add(key)
        loc = "logical:" + path
        if loc not in found:
            add(loc, "KNW", "file:" + path, mnemonic=key)
        found[loc]["aliases"] = sorted(set(found[loc]["aliases"] + ["domain-pack:" + key]))

    # Workflow steps have explicit stable keys independent of their display order.
    capabilities = docs.get("catalog/capabilities.yaml", {})
    for route in capabilities.get("outcome_routes", []):
        route_id = route["route_id"]
        parent = f"record:catalog/capabilities.yaml#outcome_routes/{route_id}"
        for step in route["steps"]:
            key = step.get("step_id")
            if not isinstance(key, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key):
                raise ValueError(f"invalid or missing step_id in outcome {route_id}")
            component = step.get("component_id")
            if not any(component in obj["aliases"] for obj in found.values()):
                raise ValueError(f"unknown step component in outcome {route_id}: {component}")
            add(f"{parent}/steps/{key}", "TSK", parent,
                [f"outcome-step:{route_id}:{key}"], f"{route_id}-{key}")

    # Read only frontmatter to discover independently managed register records.
    # File identities remain separate. A project plan is a representation of its
    # indexed PRJ record, never a second project.
    register_types = {
        "opportunities": ("OPP", "id", r"OPP-[0-9]{4}-[0-9]{3,}"),
        "decisions": ("DEC", "id", r"DEC-[0-9]{4}-[0-9]{3,}"),
        "forecasts": ("FCST", "forecast_id", r"FCST-[0-9]{4}-[0-9]{4,}"),
    }

    def frontmatter(path):
        with (root / path).open(encoding="utf-8") as stream:
            if stream.readline().strip() != "---":
                raise ValueError(f"missing register identifier frontmatter: {path}")
            lines = []
            for line in stream:
                if line.strip() == "---":
                    data = yaml.safe_load("".join(lines))
                    if isinstance(data, dict):
                        return data
                    break
                lines.append(line)
        raise ValueError(f"invalid register identifier frontmatter: {path}")

    def children(data, collection, field, kind, prefix, native_id, parent):
        rows = data.get(collection, [])
        if not isinstance(rows, list):
            raise ValueError(f"{collection} must be a list: {native_id}")
        for row in rows:
            key = row.get(field) if isinstance(row, dict) else None
            if not isinstance(key, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key):
                raise ValueError(f"invalid or missing {field}: {native_id}")
            alias = f"{prefix}:{native_id}:{key}"
            add(f"nested:{native_id}/{collection}/{key}", kind, parent, [alias], f"{native_id}-{key}")

    project_plans = set()
    for p in paths:
        pp = PurePosixPath(p)
        parts = pp.parts
        if parts[0] != "registers" or pp.suffix != ".md" or pp.name == "README.md":
            continue
        if len(parts) == 4 and parts[1] == "projects" and pp.name == "plan.md":
            key = parts[2]
            if not re.fullmatch(r"PRJ-[0-9]{4}-[0-9]{3,}", key) or frontmatter(p).get("id") != key:
                raise ValueError(f"project identifier does not match plan path: {p}")
            loc = f"record:registry/projects.yaml#projects/{key}"
            if loc not in found:
                raise ValueError(f"project plan missing master project identity: {p}")
            found[loc]["aliases"] = sorted(set(found[loc]["aliases"] + [f"project-plan:{key}"]))
            project_plans.add(loc)
            children(frontmatter(p), "deliverables", "deliverable_id", "DLV", "deliverable", key, loc)
            continue
        if pp.stem.startswith("LL-"):
            kind, field, pattern = "LL", "id", r"LL-[0-9]{4}-[0-9]{3,}"
        elif len(parts) == 3 and parts[1] in register_types:
            kind, field, pattern = register_types[parts[1]]
        else:
            continue
        key = frontmatter(p).get(field)
        if not isinstance(key, str) or not re.fullmatch(pattern, key) or key != pp.stem:
            raise ValueError(f"register identifier does not match filename: {p}")
        loc = f"record:{p}#{field}/{key}"
        add(loc, kind, "file:" + p, [key], key)
        if kind == "OPP":
            children(frontmatter(p), "lots", "lot_id", "LOT", "lot", key, loc)
        elif kind == "DEC":
            children(frontmatter(p), "evidence", "evidence_id", "EVD", "evidence", key, loc)
    for loc, obj in found.items():
        if loc.startswith("record:registry/projects.yaml#projects/") and loc not in project_plans:
            raise ValueError(f"master project missing indexed plan: {loc}")

    for p in ("db/neon-schema.sql", "db/migrations/016-contextual-parties.sql"):
        if p not in paths:
            continue
        add("logical:" + p, "SCH", "file:" + p, mnemonic="NEON-SCHEMA" if p == "db/neon-schema.sql" else p)
        sql = (root / p).read_text(encoding="utf-8")
        objects = set((k.upper(), n) for k,n in re.findall(
            r"(?im)^\s*CREATE\s+(?:OR\s+REPLACE\s+)?(TABLE|VIEW|SCHEMA)\s+(?:IF\s+NOT\s+EXISTS\s+)?([a-z_][a-z0-9_.]*)", sql))
        for kind, name in sorted(objects):
            add(f"sql:{kind.lower()}:{name}", {"TABLE":"TBL","VIEW":"VW","SCHEMA":"SCH"}[kind],
                "file:" + p, mnemonic=name)
    return found


def index(entries):
    result = {}
    for row in entries:
        for key in [row["uid"], *row["aliases"]]:
            if key in result:
                raise ValueError(f"duplicate UID or alias: {key}")
            result[key] = row
    return result


def validate(ledger, expected, spec, previous=None):
    errors = []
    serials, uids, active = {}, {}, {}
    rows = ledger["entries"]
    for row in rows:
        uid = row["uid"]
        match = UID.fullmatch(uid)
        if not match:
            errors.append(f"invalid UID {uid}")
            continue
        serial, kind, scope = match.groups()
        n = int(serial)
        if not n or n in serials:
            errors.append(f"duplicate or zero serial {serial}")
        serials[n], uids[uid] = row, row
        if kind not in spec["types"] or scope not in spec["scopes"]:
            errors.append(f"unknown type/scope {uid}")
        if row["status"] == "active":
            loc = row["locator"]
            if loc in active:
                errors.append(f"duplicate active locator {loc}")
            active[loc] = row
    try:
        lookup = index(rows)
        for loc in active:
            if loc in lookup:
                errors.append(f"locator collides with UID/alias {loc}")
    except ValueError as e:
        errors.append(str(e))
    for loc in sorted(set(expected) - set(active)):
        errors.append(f"missing identity {loc}")
    for loc in sorted(set(active) - set(expected)):
        errors.append(f"stale identity {loc}; review move/retirement")
    prior_uids = {r["uid"] for r in previous["entries"]} if previous else set()
    for loc in set(active) & set(expected):
        row, obj = active[loc], expected[loc]
        match = UID.fullmatch(row["uid"])
        if match and match.group(2) != obj["type"]:
            errors.append(f"wrong type {loc}")
        if match and row["uid"] not in prior_uids and previous is not None and match.group(3) != obj["scope"]:
            errors.append(f"wrong allocation scope {loc}")
        if not set(obj["aliases"]).issubset(row["aliases"]):
            errors.append(f"missing source alias {loc}")
        parent = active.get(obj["parent"]) if obj["parent"] else None
        if obj["parent"] and parent is None:
            errors.append(f"missing parent {loc}")
        if row["parent_uid"] != (parent["uid"] if parent else None):
            errors.append(f"wrong parent {loc}")
    for row in rows:
        seen, parent = {row["uid"]}, row["parent_uid"]
        while parent is not None:
            if parent in seen or parent not in uids:
                errors.append(f"invalid parent chain {row['uid']}")
                break
            seen.add(parent)
            parent = uids[parent]["parent_uid"]
    if previous is not None:
        old = {int(UID.fullmatch(r["uid"]).group(1)):r for r in previous["entries"]}
        for n, before in old.items():
            after = serials.get(n)
            if after is None or after["uid"] != before["uid"]:
                errors.append(f"allocation removed or changed: {before['uid']}")
                continue
            if before["status"] != "active" and after["status"] == "active":
                errors.append(f"retired allocation reactivated: {after['uid']}")
            if before["locator"] != after["locator"] and before["locator"] not in after["previous_locators"]:
                errors.append(f"move missing old locator: {after['uid']}")
            if not set(before["previous_locators"]).issubset(after["previous_locators"]):
                errors.append(f"locator history removed: {after['uid']}")
            if not set(before["aliases"]).issubset(after["aliases"]):
                errors.append(f"alias history removed: {after['uid']}")
        for n in set(serials) - set(old):
            if n <= max(old, default=0):
                errors.append(f"serial reused below high-water mark: {n}")
    return sorted(set(errors))


def propose(ledger, expected, spec):
    rows = [dict(x) for x in ledger["entries"]]
    active = {r["locator"]:r for r in rows if r["status"] == "active"}
    stale = set(active) - set(expected)
    if stale:
        raise ValueError("review move/retirement first: " + ", ".join(sorted(stale)))
    top = max((int(UID.fullmatch(r["uid"]).group(1)) for r in rows), default=0)
    new = []
    for loc in sorted(set(expected) - set(active)):
        obj = expected[loc]
        top += 1
        if top > 9999999999:
            raise ValueError("serial space exhausted")
        # Remove only known legacy business-ID prefixes from NEW allocations.
        # Existing serial UIDs, including their frozen mnemonic, are never rewritten.
        raw = obj["mnemonic"]
        prefix = {"OWN":"OWN", "BUY":"ENT-BUY", "SUP":"ENT-SUP", "PRD":"PRD"}.get(obj["type"])
        if prefix:
            qualified = f"{prefix}-{obj['scope']}-"
            if raw.upper().startswith(qualified) and raw[len(qualified):]:
                raw = raw[len(qualified):]
        mnemonic = re.sub("[^A-Z0-9]+", "-", raw.upper()).strip("-")[:48].rstrip("-") or "ITEM"
        row = dict(uid=f"OIH-{top:010d}-{obj['type']}-{obj['scope']}-{mnemonic}",
                   locator=loc, parent_uid=None, aliases=obj["aliases"],
                   status="active", previous_locators=[])
        active[loc] = row
        rows.append(row)
        new.append(loc)
    for loc in new:
        parent = expected[loc]["parent"]
        active[loc]["parent_uid"] = active[parent]["uid"] if parent else None
    result = {"schema_version":1,"entries":rows}
    errors = validate(result, expected, spec, ledger)
    if errors:
        raise ValueError("\n".join(errors))
    return result


def resolve(ledger, key):
    result = index(ledger["entries"]).get(key)
    matches = [r for r in ledger["entries"] if r["status"] == "active" and r["locator"] == key]
    if (result and matches) or len(matches) > 1:
        raise ValueError(f"ambiguous identity: {key}")
    if result is None and not matches:
        raise ValueError(f"unknown identity: {key}")
    return result or matches[0]


def semantic_projection(ledger):
    """Deterministic INTERNAL pilot; no payloads, raw aliases or path locators.

    The .invalid IRI namespace is intentionally non-production. The source
    entity identifies a canonical JSON serialization of the ledger, not a
    claimed Git commit, business fact or external source.
    """
    import hashlib

    base = "https://oih.invalid/"
    digest = hashlib.sha256(json.dumps(
        ledger, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")).hexdigest()
    source = base + "ledger/sha256/" + digest
    graph = [{"@id": source, "@type": ["prov:Entity"],
              "dcterms:identifier": "sha256:" + digest}]
    schemes = set()
    for row in sorted(ledger["entries"], key=lambda r: r["uid"]):
        kind = UID.fullmatch(row["uid"]).group(2)
        node = {"@id": base + "id/" + row["uid"],
                "@type": ["oih:ManagedIdentity"],
                "dcterms:identifier": row["uid"],
                "oih:objectType": kind,
                "oih:status": row["status"],
                "prov:wasDerivedFrom": {"@id": source}}
        if row["parent_uid"] is not None:
            node["dcterms:isPartOf"] = {"@id": base + "id/" + row["parent_uid"]}
        if kind == "TAX":
            tax = [re.fullmatch(r"taxonomy:(sectors|domains|industries):([a-z0-9]+(?:-[a-z0-9]+)*)", alias)
                   for alias in row["aliases"]]
            tax = [match for match in tax if match]
            if len(tax) > 1:
                raise ValueError("ambiguous taxonomy mapping: " + row["uid"])
            if tax:
                dimension, slug = tax[0].groups()
                scheme = base + "scheme/" + dimension
                schemes.add(scheme)
                node["@type"].append("skos:Concept")
                node["skos:notation"] = slug
                node["skos:inScheme"] = {"@id": scheme}
        graph.append(node)
    graph.extend({"@id": scheme, "@type": ["skos:ConceptScheme"]}
                 for scheme in sorted(schemes))
    return {"@context": {
        "@version": 1.1,
        "oih": base + "vocab/",
        "dcterms": "http://purl.org/dc/terms/",
        "prov": "http://www.w3.org/ns/prov#",
        "skos": "http://www.w3.org/2004/02/skos/core#",
    }, "@graph": graph}


def baseline(root, ref):
    if not ref:
        return None
    subprocess.check_call(["git", "cat-file", "-e", ref + "^{commit}"], cwd=root)
    paths = subprocess.check_output(["git", "ls-tree", "-r", "--name-only", ref, "--", LEDGER], cwd=root, text=True)
    if LEDGER not in paths.splitlines():
        return None
    return json.loads(subprocess.check_output(["git","show",f"{ref}:{LEDGER}"], cwd=root, text=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check","propose","resolve","semantic"])
    parser.add_argument("key", nargs="?")
    parser.add_argument("--base-ref")
    args = parser.parse_args()
    try:
        ledger, spec, schema = load(ROOT, LEDGER), yaml.safe_load((ROOT / SPEC).read_text()), load(ROOT, SCHEMA)
        jsonschema.validate(ledger, schema)
        if args.command == "resolve":
            print(json.dumps(resolve(ledger, args.key), indent=2))
            return 0
        expected = discover(ROOT, spec)
        if args.command == "propose":
            result = propose(ledger, expected, spec)
            jsonschema.validate(result, schema)
            print(json.dumps(result, indent=2))
            return 0
        errors = validate(ledger, expected, spec, baseline(ROOT, args.base_ref))
        if errors:
            print("\n".join(errors), file=sys.stderr)
            return 1
        if args.command == "semantic":
            print(json.dumps(semantic_projection(ledger), indent=2))
            return 0
        print(f"IDENTIFIERS OK: {len(expected)} active locators; {len(ledger['entries'])} lifetime allocations")
        return 0
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError,
            jsonschema.ValidationError, yaml.YAMLError) as e:
        print(f"IDENTIFIER ERROR: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
