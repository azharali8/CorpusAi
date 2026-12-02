"""
Shared cryptographic hashing utilities for CorpusAI.

Provides canonical, streaming SHA-256 and MD5 operations with unified handling
for files and raw bytes to prevent redundant implementations and avoid memory
exhaustion on large archival packages or WARC records.
"""

import hashlib
from pathlib import Path
from typing import Sequence, Tuple, Union

DEFAULT_CHUNK_SIZE: int = 65536


def _create_hasher(algorithm: str):
    """Instantiate a hashlib hash object for a supported algorithm name."""
    algo_clean = algorithm.strip().lower()
    if algo_clean == "sha256":
        return hashlib.sha256()
    if algo_clean == "md5":
        return hashlib.md5()
    raise ValueError(f"Unsupported hashing algorithm: {algorithm!r}")


def _validate_chunk_size(chunk_size: int) -> None:
    """Validate that chunk_size is a positive integer."""
    if not isinstance(chunk_size, int) or isinstance(chunk_size, bool):
        raise TypeError(f"chunk_size must be an integer, got {type(chunk_size).__name__}")
    if chunk_size <= 0:
        raise ValueError(f"chunk_size must be a positive integer, got {chunk_size}")


def _hash_stream_validated(
    stream,
    algorithms: Union[str, Sequence[str]],
    chunk_size: int = DEFAULT_CHUNK_SIZE,
) -> Tuple[list[str], int]:
    """
    Core streaming hash implementation.  Caller must have already validated
    *chunk_size*; this function does **not** call ``_validate_chunk_size``.

    Returns: (list_of_hexdigests, total_bytes_read)
    """
    if isinstance(algorithms, str):
        algo_list = [algorithms]
    else:
        algo_list = list(algorithms)

    if not algo_list:
        raise ValueError("At least one algorithm must be specified")

    hashers = [_create_hasher(algo) for algo in algo_list]
    total_bytes = 0

    while chunk := stream.read(chunk_size):
        for h in hashers:
            h.update(chunk)
        total_bytes += len(chunk)

    return [h.hexdigest() for h in hashers], total_bytes


def _hash_stream(
    stream,
    algorithms: Union[str, Sequence[str]],
    chunk_size: int = DEFAULT_CHUNK_SIZE,
) -> Tuple[list[str], int]:
    """
    Validate *chunk_size* once, then process an open binary stream in chunks,
    updating hash states in a single pass.

    Returns: (list_of_hexdigests, total_bytes_read)
    """
    _validate_chunk_size(chunk_size)
    return _hash_stream_validated(stream, algorithms, chunk_size)


def _hash_file(
    file_path: Union[str, Path],
    algorithms: Union[str, Sequence[str]],
    chunk_size: int = DEFAULT_CHUNK_SIZE,
) -> Tuple[list[str], int]:
    """
    Validate chunk_size, open file, and compute digests and byte count in a single pass.
    """
    _validate_chunk_size(chunk_size)
    with open(file_path, "rb") as fh:
        return _hash_stream_validated(fh, algorithms, chunk_size)


def hash_bytes(data: bytes, algorithm: str) -> str:
    """Compute the hexadecimal digest of bytes for a supported algorithm."""
    h = _create_hasher(algorithm)
    h.update(data)
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    """Compute the hexadecimal SHA-256 digest of bytes."""
    return hash_bytes(data, "sha256")


def md5_bytes(data: bytes) -> str:
    """Compute the hexadecimal MD5 digest of bytes."""
    return hash_bytes(data, "md5")


def sha256_file(file_path: Union[str, Path], chunk_size: int = DEFAULT_CHUNK_SIZE) -> str:
    """
    Compute the hexadecimal SHA-256 digest of a file using streaming chunks.

    Raises FileNotFoundError if file_path does not exist.
    Raises IsADirectoryError (or PermissionError on Windows) if file_path is a directory.
    Raises ValueError if chunk_size is not a positive integer.
    Raises TypeError if chunk_size is not an integer.
    """
    digests, _ = _hash_file(file_path, ["sha256"], chunk_size=chunk_size)
    return digests[0]


def md5_file(file_path: Union[str, Path], chunk_size: int = DEFAULT_CHUNK_SIZE) -> str:
    """
    Compute the hexadecimal MD5 digest of a file using streaming chunks.

    Raises FileNotFoundError if file_path does not exist.
    Raises IsADirectoryError (or PermissionError on Windows) if file_path is a directory.
    Raises ValueError if chunk_size is not a positive integer.
    Raises TypeError if chunk_size is not an integer.
    """
    digests, _ = _hash_file(file_path, ["md5"], chunk_size=chunk_size)
    return digests[0]


def compute_file_md5_and_sha256(
    file_path: Union[str, Path],
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    multithreaded: bool = False,
) -> Tuple[str, str, int]:
    """
    Compute MD5, SHA-256, and byte size of a file in a single pass without
    loading the entire file into RAM.

    The ``multithreaded`` parameter remains accepted for backward compatibility
    but no longer enables concurrent execution; both values use sequential hashing.

    Returns (md5_hex, sha256_hex, total_bytes).
    Raises FileNotFoundError if file_path does not exist.
    Raises IsADirectoryError (or PermissionError on Windows) if file_path is a directory.
    Raises ValueError if chunk_size is not a positive integer.
    Raises TypeError if chunk_size is not an integer.
    """
    digests, total_bytes = _hash_file(file_path, ["md5", "sha256"], chunk_size=chunk_size)
    return digests[0], digests[1], total_bytes
