"""Create a clean zip archive for uploading to PythonAnywhere Free Tier."""
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent.parent
OUT_ZIP = ROOT / 'deploy' / 'smarak-portfolio-pythonanywhere.zip'

EXCLUDE_DIRS = {
    'node_modules',
    'staticfiles',
    'media',
    '.venv',
    '__pycache__',
    '.git',
}
EXCLUDE_FILES = {'.env', 'db.sqlite3', 'smarak-portfolio-pythonanywhere.zip'}
EXCLUDE_SUFFIXES = {'.pyc', '.pyo', '.log', '.map'}


def build_zip() -> Path:
    OUT_ZIP.parent.mkdir(parents=True, exist_ok=True)
    if OUT_ZIP.exists():
        OUT_ZIP.unlink()

    with zipfile.ZipFile(OUT_ZIP, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(ROOT.rglob('*')):
            rel = path.relative_to(ROOT)
            if any(part in EXCLUDE_DIRS for part in rel.parts):
                continue
            if path.is_dir():
                continue
            if path.name in EXCLUDE_FILES or path.suffix in EXCLUDE_SUFFIXES:
                continue
            zf.write(path, arcname=rel.as_posix())
    return OUT_ZIP


if __name__ == '__main__':
    archive = build_zip()
    size_kb = archive.stat().st_size / 1024
    print(f'Built {archive} ({size_kb:.1f} KB)')
