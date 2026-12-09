import hashlib

import pytest

from scripts.download_data import ChecksumError, install


def sha(data):
    return hashlib.sha256(data).hexdigest()


def test_install_replaces_file_when_checksum_matches(tmp_path):
    dest = tmp_path / "details.csv"
    dest.write_bytes(b"lama")
    install(b"baru", dest, sha(b"baru"))
    assert dest.read_bytes() == b"baru"


def test_install_keeps_old_file_when_checksum_differs(tmp_path):
    dest = tmp_path / "details.csv"
    dest.write_bytes(b"lama")
    with pytest.raises(ChecksumError, match="details.csv"):
        install(b"rusak", dest, sha(b"baru"))
    assert dest.read_bytes() == b"lama"
    assert sorted(p.name for p in tmp_path.iterdir()) == ["details.csv"]
