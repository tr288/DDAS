import hashlib
from pathlib import Path


def hamming_similarity(left: str, right: str) -> int:
    distance = (int(left, 16) ^ int(right, 16)).bit_count()
    return round((64 - distance) * 100 / 64)


def file_fingerprints(path: Path) -> tuple[str, str, int]:
    """Return SHA-256, a 64-bit SimHash fuzzy fingerprint, and byte count.

    SimHash compares content-derived chunk hashes by Hamming distance, making it
    resilient to localized changes. It is intentionally not used as a security
    hash; SHA-256 remains the exact-match authority.
    """
    sha256 = hashlib.sha256()
    vectors = [0] * 64
    size = 0
    with path.open("rb") as stream:
        while chunk := stream.read(64 * 1024):
            size += len(chunk)
            sha256.update(chunk)
            value = int.from_bytes(hashlib.blake2b(chunk, digest_size=8).digest(), "big")
            for bit in range(64):
                vectors[bit] += 1 if value & (1 << bit) else -1
    if size == 0:
        value = int.from_bytes(hashlib.blake2b(b"", digest_size=8).digest(), "big")
        vectors = [1 if value & (1 << bit) else -1 for bit in range(64)]
    fuzzy = sum((1 << bit) for bit, score in enumerate(vectors) if score >= 0)
    return sha256.hexdigest(), f"{fuzzy:016x}", size
