"""Validate the deliberately small M5 Codex role-file subset (Python 3.11+)."""
from pathlib import Path
import re
import sys
import tomllib

root = Path(__file__).resolve().parents[2]
directory = root / "agents" / "codex"
expected = {"architect", "developer", "code-reviewer", "qa-engineer", "design-reviewer", "client"}
required = {"name", "description", "developer_instructions"}
errors = []
names = set()
for path in sorted(directory.glob("*.toml")):
    try:
        with path.open("rb") as file:
            data = tomllib.load(file)
    except (OSError, tomllib.TOMLDecodeError) as error:
        errors.append(f"{path.name}: {error}")
        continue
    if set(data) != required:
        errors.append(f"{path.name}: expected only {sorted(required)}")
        continue
    if any(not isinstance(data[key], str) or not data[key].strip() for key in required):
        errors.append(f"{path.name}: fields must be nonempty strings")
        continue
    name = data["name"]
    if name != path.stem or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        errors.append(f"{path.name}: name must match filename and naming convention")
    if name in names:
        errors.append(f"{path.name}: duplicate name")
    names.add(name)
if names != expected:
    errors.append(f"Expected {sorted(expected)}, found {sorted(names)}")
if errors:
    print("\n".join(errors), file=sys.stderr)
    sys.exit(1)
print(f"Validated {len(names)} Codex agent files.")
