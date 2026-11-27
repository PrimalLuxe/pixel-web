from pathlib import Path
import hashlib, json, sys
ROOT = Path(__file__).resolve().parent
registry = json.loads((ROOT / "asset_registry.json").read_text())
errors = []
expected = {s["path"] for s in registry["sources"]}
actual = {p.relative_to(ROOT).as_posix() for p in (ROOT / "assets" / "originals").rglob("*") if p.is_file()}
for p in sorted(expected - actual): errors.append(f"MISSING: {p}")
for p in sorted(actual - expected): errors.append(f"UNREGISTERED: {p}")
for s in registry["sources"]:
    p = ROOT / s["path"]
    if p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest() != s["sha256"]:
        errors.append(f"MODIFIED: {s['id']} {s['path']}")
if errors:
    print("\n".join(errors)); sys.exit(1)
print(f"PASS: {len(expected)} original source files match the manifest.")
