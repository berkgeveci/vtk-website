"""Rebuild the User's Guide chapter downloads and the Learn VTK notebook download."""

from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


def write_zip(destination, members):
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name, path in members:
            # Stable timestamps and permissions keep unchanged downloads byte-identical.
            member = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            member.create_system = 3
            member.external_attr = 0o100644 << 16
            archive.writestr(member, path.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)
    contents = buffer.getvalue()
    if not destination.exists() or destination.read_bytes() != contents:
        destination.write_bytes(contents)


def package_chapter(chapter):
    members = []
    for path in sorted(chapter.rglob("*")):
        name = path.relative_to(chapter)
        if not path.is_file() or path.suffix == ".pyc":
            continue
        if any(part.startswith(".") or part == "__pycache__" for part in name.parts):
            continue
        members.append((name.as_posix(), path))
    write_zip(chapter.with_suffix(".zip"), members)


if __name__ == "__main__":
    public = Path(__file__).resolve().parents[1] / "src" / "public"
    examples = public / "guide" / "examples"
    for chapter in sorted(examples.glob("chapter-[0-9][0-9]")):
        if chapter.is_dir():
            package_chapter(chapter)
    learn = public / "learn" / "examples"
    files = [learn / "knee-jupyter.ipynb", learn / "vtk_view.py", public / "whats-new/knee-scan.vti"]
    write_zip(learn / "knee-jupyter.zip", [(path.name, path) for path in files])
