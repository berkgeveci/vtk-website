"""Rebuild the User's Guide example downloads from their editable chapter directories."""

from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


def package_chapter(chapter):
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        for path in sorted(chapter.rglob("*")):
            name = path.relative_to(chapter)
            if not path.is_file() or path.suffix == ".pyc":
                continue
            if any(part.startswith(".") or part == "__pycache__" for part in name.parts):
                continue
            # Stable timestamps and permissions keep unchanged downloads byte-identical.
            member = ZipInfo(name.as_posix(), date_time=(1980, 1, 1, 0, 0, 0))
            member.create_system = 3
            member.external_attr = 0o100644 << 16
            archive.writestr(member, path.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)
    destination = chapter.with_suffix(".zip")
    contents = buffer.getvalue()
    if not destination.exists() or destination.read_bytes() != contents:
        destination.write_bytes(contents)


if __name__ == "__main__":
    examples = Path(__file__).resolve().parents[1] / "src" / "public" / "guide" / "examples"
    for chapter in sorted(examples.glob("chapter-[0-9][0-9]")):
        if chapter.is_dir():
            package_chapter(chapter)
