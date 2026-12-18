"""Build the collection and standalone downloads for the VTK and trame gallery."""
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

root = Path(__file__).resolve().parents[1]
source = root / "examples/trame"
public = root / "src/public"
manifest = json.loads((source / "exhibits.json").read_text())
shared = {"app.py", "scene.py", "pyproject.toml", "README.md", "style/gallery.css"}
site_data = {
    "data/head-ct.vti": public / "learn/data/head-ct.vti",
    "data/cow.g": public / "guide/examples/chapter-05/data/cow.g",
}


def bundle(name, exhibits):
    files = shared.copy()
    for spec in exhibits.values():
        files.add(spec["module"] + ".py")
        files.update(spec["files"])
    folder = f"trame-{name}/"
    with ZipFile(public / f"gallery/trame/{name}.zip", "w", ZIP_DEFLATED) as archive:
        archive.writestr(folder + "exhibits.json", json.dumps(exhibits, indent=2))
        for file in sorted(files):
            archive.write(site_data.get(file, source / file), folder + file)


bundle("exhibits", manifest)
for key, spec in manifest.items():
    bundle(key, {key: spec})
