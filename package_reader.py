"""Build the standalone, text-only Paper Reader ZIP, without library content."""

from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import argparse

ROOT = Path(__file__).resolve().parent
READER = ROOT / "skills" / "readingdesk-paper-reader"


def build(target):
    files = {"SKILL.md": READER / "SKILL.md", "LICENSE": ROOT / "LICENSE"}
    data = {}
    for name, src in files.items():
        if src.is_symlink() or src.resolve() != src:
            raise ValueError("Refusing linked inputs")
        data[name] = src.read_text("utf-8").encode("utf-8")
    if not data["SKILL.md"].startswith(b"---\nname: readingdesk-paper-reader\n"):
        raise ValueError("Check the reader name and front matter")
    with ZipFile(target, "x") as archive:
        for name, content in data.items():
            info = ZipInfo(name)
            info.external_attr = 0o100644 << 16
            archive.writestr(info, content, compress_type=ZIP_DEFLATED)
    with ZipFile(target) as archive:
        if archive.namelist() != list(data) or any(archive.read(k) != v for k, v in data.items()):
            raise ValueError("Package verification failed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    build(parser.parse_args().zip)
