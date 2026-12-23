"""Generate or verify the complete installed Superpowers inventory."""
from pathlib import Path
import hashlib
import json
import sys

home = Path(__file__).resolve().parent
manifest = home / "superpowers.json"


def files(root):
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or path.resolve() != path:
            sys.exit("unsafe package path")
        if path.is_file():
            yield str(path.relative_to(root)), hashlib.sha256(path.read_bytes()).hexdigest()


def inventory(source):
    exports = {}
    for folder in sorted(source.iterdir()):
        if folder.is_dir():
            contents = dict(files(folder))
            exports[folder.name] = dict(entry=contents.pop("SKILL.md"), dependencies=contents)
    return exports


if manifest.is_symlink():
    sys.exit("unsafe manifest")
if sys.argv[1:] == ["generate"]:
    vendor = home.parents[1] / "vendor/superpowers"
    data = dict(format=1, version=json.loads((vendor/".claude-plugin/plugin.json").read_text())["version"],
                source="vendor/superpowers/skills", exports=inventory(vendor/"skills"),
                license={"vendor/superpowers/LICENSE": hashlib.sha256((vendor/"LICENSE").read_bytes()).hexdigest()})
    manifest.write_text(json.dumps(data, indent=2) + "\n")
else:
    data = json.loads(manifest.read_bytes())
    if (home/"LICENSE.superpowers").is_symlink() or data["format"] != 1 or hashlib.sha256((home/"LICENSE.superpowers").read_bytes()).hexdigest() != data["license"]["vendor/superpowers/LICENSE"]:
        sys.exit("invalid installed package")
    for name, info in data["exports"].items():
        if dict(files(home.parent/name)) != {"SKILL.md": info["entry"], **info["dependencies"]}:
            sys.exit("missing or changed bundled dependency in " + name)
