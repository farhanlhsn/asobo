"""Unduh katalog TidyTuesday BoardGameGeek (25 Januari 2022) ke data/ dan verifikasi SHA-256.

Jalankan dari akar proyek: python scripts/download_data.py
"""
import hashlib
import os
import sys
import tempfile
import urllib.request
from pathlib import Path

BASE = "https://raw.githubusercontent.com/rfordatascience/tidytuesday/main/data/2022/2022-01-25"
FILES = {
    "details.csv": "f49ca5c4f36c9cb881e7f42fba1407512b8e1fbbf1a53040211d36c53c46fedc",
    "ratings.csv": "cf88b6903a1beab047bf8fdfb698cd3bdf1bc2410cb57975a1c24483e3f6c090",
}
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


class ChecksumError(Exception):
    pass


def install(data, dest, expected_sha256):
    """Tulis `data` ke `dest` hanya jika checksum cocok. File lama tidak disentuh jika gagal."""
    dest = Path(dest)
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected_sha256:
        raise ChecksumError(
            f"Checksum {dest.name} tidak cocok.\n  diharapkan: {expected_sha256}\n  didapat:    {actual}\n"
            "File lama tidak diubah. Periksa koneksi atau sumber data, lalu coba lagi."
        )
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=dest.parent, prefix=f".{dest.name}.")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.chmod(tmp, 0o644)
        os.replace(tmp, dest)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def main():
    for name, digest in FILES.items():
        dest = DATA_DIR / name
        if dest.exists() and hashlib.sha256(dest.read_bytes()).hexdigest() == digest:
            print(f"{name}: sudah ada dan checksum cocok")
            continue
        print(f"{name}: mengunduh dari {BASE}/{name}")
        with urllib.request.urlopen(f"{BASE}/{name}", timeout=120) as resp:
            data = resp.read()
        try:
            install(data, dest, digest)
        except ChecksumError as e:
            print(e, file=sys.stderr)
            return 1
        print(f"{name}: tersimpan ({len(data):,} B), checksum cocok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
