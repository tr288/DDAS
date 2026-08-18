from pathlib import Path
from app.services.fingerprints import file_fingerprints, hamming_similarity


def test_same_content_is_exact_and_fuzzy_identical(tmp_path: Path) -> None:
    first, second = tmp_path / "a.bin", tmp_path / "b.bin"
    first.write_bytes(b"research dataset" * 20_000)
    second.write_bytes(first.read_bytes())
    sha_a, fuzzy_a, size_a = file_fingerprints(first)
    sha_b, fuzzy_b, size_b = file_fingerprints(second)
    assert (sha_a, size_a) == (sha_b, size_b)
    assert hamming_similarity(fuzzy_a, fuzzy_b) == 100


def test_simhash_similarity_is_bounded() -> None:
    assert hamming_similarity("0000000000000000", "ffffffffffffffff") == 0
    assert hamming_similarity("0000000000000000", "0000000000000000") == 100
