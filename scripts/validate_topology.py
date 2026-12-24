"""Offline topology checks and pure selection fixtures; not a runtime authorization gateway."""
from itertools import combinations
from pathlib import Path

TIERS = {"Public", "Internal", "Confidential-NDA", "Restricted"}
SENSITIVE = {"Confidential-NDA", "Restricted"}


def values(value):
    return set(value if isinstance(value, list) else [value])


def rank(row, keys):
    return (-sum(row.get(k, "*") != "*" for k in keys), row["priority"])


def select_binding(rows, context, keys, authorized=False):
    if any(not context.get(k) or context[k] == "*" for k in keys):
        return None
    if context.get("sensitivity") not in TIERS and "sensitivity" in keys:
        return None
    if context.get("sensitivity") in SENSITIVE and not authorized:
        return None
    matches = [r for r in rows if all(
        "*" in values(r.get(k, "*")) or context[k] in values(r[k])
        for k in keys)]
    matches.sort(key=lambda r: rank(r, keys))
    if not matches or (len(matches) > 1 and rank(matches[0], keys) == rank(matches[1], keys)):
        return None
    return matches[0]


def validate(storage, adapters, companies):
    errors = []
    known = {c["id"] for c in companies["companies"]}
    ports = {p["port_id"] for p in adapters["ports"]}
    db = storage["datastore_topology"]
    topology = adapters["binding_topology"]

    def unique(rows, key):
        ids = [r[key] for r in rows]
        if len(ids) != len(set(ids)):
            errors.append("duplicate " + key)
        return {r[key]: r for r in rows}

    def group(row):
        return row.get("port_id", row.get("capability"))

    rules = unique([dict(r, group=group(r)) for r in topology["topology_rules"]], "group")
    if rules.get("PORT-REPO", {}).get("topology_mode") != "singleton":
        errors.append("repository must be singleton")
    stores = unique(db["datastores"], "datastore_id")
    instances = unique(topology["instances"], "instance_id")
    unique(db["bindings"] + topology["bindings"], "binding_id")
    if db["default_datastore_id"] not in stores:
        errors.append("unknown default datastore")
    for name, rule in rules.items():
        if name not in ports and name != "ai_model_routing":
            errors.append("unknown topology port " + str(name))
        if rule["topology_mode"] == "singleton" and sum(group(i) == name for i in instances.values()) > 1:
            errors.append("multiple singleton instances")
    for instance in instances.values():
        if group(instance) not in rules or group(instance) == "PORT-DB":
            errors.append("invalid instance group")
        if instance["status"] not in {"configured_default", "owner_approval_required"} and not instance.get("approval_ref"):
            errors.append("additional instance requires approval reference")
    for store in stores.values():
        if store["port_id"] != "PORT-DB" or store["isolation_mode"] not in db["supported_modes"]:
            errors.append("invalid datastore")
        if store["datastore_id"] != db["default_datastore_id"] and not store.get("approval_ref"):
            errors.append("additional datastore requires approval reference")

    def check(rows, targets, target_key, keys):
        for row in rows:
            target = targets.get(row[target_key])
            if target is None or (target_key == "instance_id" and group(target) != group(row)):
                errors.append("invalid binding target " + row["binding_id"])
            if row.get("own_company_id", "*") not in known | {"*"}:
                errors.append("unknown company " + row["binding_id"])
            if not isinstance(row.get("priority"), int) or isinstance(row.get("priority"), bool):
                errors.append("invalid priority " + row["binding_id"])
            if "sensitivity" in row and not values(row["sensitivity"]) <= TIERS:
                errors.append("invalid sensitivity " + row["binding_id"])
            if values(row.get("sensitivity", [])) & SENSITIVE and target and not (
                target.get("status") == "owner_approval_required" or row.get("approval_ref")
            ):
                errors.append("sensitive binding requires approval " + row["binding_id"])
        for a, b in combinations(rows, 2):
            if rank(a, keys) == rank(b, keys) and all(
                "*" in values(a.get(k, "*")) or "*" in values(b.get(k, "*"))
                or values(a[k]) & values(b[k]) for k in keys
            ):
                errors.append("ambiguous bindings " + a["binding_id"] + " / " + b["binding_id"])

    check(db["bindings"], stores, "datastore_id", rules["PORT-DB"]["binding_keys"])
    for name, rule in rules.items():
        rows = [r for r in topology["bindings"] if group(r) == name]
        if name == "PORT-DB" and rows:
            errors.append("database bindings must be delegated")
        check(rows, instances, "instance_id", [k for k in rule.get("binding_keys", []) if k != "instance_id"])
    if any(group(r) not in rules for r in topology["bindings"]):
        errors.append("unknown binding group")
    return errors


def main():
    import yaml
    root = Path(__file__).resolve().parent.parent
    def load(path):
        return yaml.safe_load((root / path).read_text(encoding="utf-8"))
    errors = validate(load("catalog/storage-routing.yaml"), load("catalog/port-adapters.yaml"),
                      load("registry/companies.yaml"))
    print("\n".join(errors) if errors else "TOPOLOGY OK")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
