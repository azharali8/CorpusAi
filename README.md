# CorpusAI — An Open-Source Research Engineering Framework

CorpusAI is an open-source research engineering framework for reproducible web data collection, deterministic extraction, incremental crawling, provenance-preserving archival, and offline replay.

## What it does

CorpusAI crawls configured web portals, captures HTML/JSON responses and assets into WARC/WACZ archives, tracks crawl state across baseline and incremental runs, and packages verified artifacts with SHA-256 manifests for local or S3-backed storage and optional Zenodo sandbox deposit.

## Key capabilities

- **Baseline and incremental crawling** with robots.txt checks, bounded retries, and budget/anomaly exit codes.
- **WARC/WACZ archival & offline replay** with isolated headless browser rendering (`127.0.0.1` loopback-only proxy isolation).
- **Cryptographic integrity** via streaming MD5/SHA-256 hashing, manifest generation, and canonical path containment.
- **Durable state & storage** supporting local filesystem locking/state (`local`) and AWS S3 lease/CAS coordination (`s3`), plus SQLite/SQLAlchemy deposit persistence.
- **Dry-run mode** (`--dry-run`) to inspect resolved portal configuration without making HTTP requests or disk writes.

## Quick start

**Prerequisites:** Python `>=3.11,<3.14` and [`uv`](https://docs.astral.sh/uv/).

```bash
# Install core and test dependencies
uv sync --extra test

# Optional: install Pillow for screenshot comparison
uv sync --extra test --extra screenshots

# Verify CLI configuration without network calls or disk writes
uv run python -m src.corpusai_run --portal wordpress-news --mode baseline --dry-run
```

## Usage

Run the archival orchestrator via `python -m src.corpusai_run`:

```bash
# Baseline crawl (local storage)
uv run python -m src.corpusai_run --portal wordpress-news --mode baseline

# Incremental crawl against an existing baseline
uv run python -m src.corpusai_run --portal wordpress-news --mode incremental

# S3-backed durable state
uv run python -m src.corpusai_run --portal wordpress-news --mode incremental --storage-backend s3 --s3-bucket my-bucket --s3-prefix corpusai/
```

### Supported CLI options

- `--portal PORTAL` (required): Target portal identifier (e.g. `wordpress-news`).
- `--mode {baseline,incremental}` (required): Crawl execution mode.
- `--results-dir RESULTS_DIR`: Override for results base directory.
- `--dry-run`: Parse arguments and resolve configuration without HTTP calls or file writes.
- `--log-level {DEBUG,INFO,WARNING,ERROR}`: Console logging level (default: `INFO`).
- `--reconcile-catalog`: Audit and reconcile catalog with verified packages before running.
- `--cleanup-staging`: Execute conservative retention cleanup on raw staging runs.
- `--storage-backend {local,s3}`: Remote storage backend (default: `local`).
- `--s3-bucket S3_BUCKET`: S3 bucket name (required when `--storage-backend=s3`).
- `--s3-prefix S3_PREFIX`: S3 key prefix (default: empty string).
- `--runner-id RUNNER_ID`: Unique runner identifier for lease tracking (auto-generated if omitted).

## Configuration

- **Portal configs**: Defined in `PORTAL_CONFIGS` in `src/corpusai_run.py`.
- **Environment variables**:
  - `CORPUSAI_BROWSER_PATH`: Optional path to a Chromium-compatible browser executable (`chrome` or `msedge`) for offline replay.
  - Standard AWS credentials / environment configuration when using `--storage-backend=s3`.

## How it works

1. **CLI & Locking (`src/corpusai_run.py`)**: Parses arguments, acquires an exclusive local portal lock (and an S3 lease + heartbeat when `--storage-backend=s3`).
2. **Crawl & Capture (`src/crawling_logic/`, `src/downloader.py`)**: Discovers pages, fetches content, and writes WARC/WACZ artifacts (`src/warc_utils.py`).
3. **Packaging & Verification (`src/archive_package.py`, `src/utils/crypto.py`)**: Computes streaming SHA-256 manifests and validates package integrity.
4. **Storage & Deposit (`src/storage/`, `src/s3_storage_backend.py`, `src/zenodo_stuff/`)**: Persists catalog/state locally or to S3 and supports repository deposit orchestration.

## Data preservation and security

- **Path containment**: `resolve_contained_path()` (`src/utils/paths.py`) enforces canonical containment and rejects symlink/traversal escapes.
- **Offline replay isolation**: `get_browser_isolation_flags()` (`src/utils/browser.py`) routes external browser requests to an unroutable blackhole (`127.0.0.1:9`) while allowing only loopback replay.
- **S3 upload safety**: Enforces a 5 GB (`5_000_000_000` bytes) single-PUT boundary and 8 MiB streaming multipart uploads with abort-on-failure.

## Development and testing

```bash
# Run the test suite
uv run python -m pytest tests/ --tb=short

# Compile-check all source and test files
uv run python -m compileall -q src tests
```

## Project status and limitations

CorpusAI (`0.1.0`) is an actively developed open-source research engineering framework with implemented crawling, extraction, storage, preservation, verification, and replay capabilities. Optional and environment-dependent components include live S3 integration tests (`tests/integration/test_live_s3_storage.py`, skipped without AWS credentials), Zenodo sandbox deposit orchestration, and headless browser replay (`tests/test_browser_replay.py`, which requires a Chromium/Edge binary able to launch Crashpad in the host environment).

## License and third-party notices

Licensed under the Apache License, Version 2.0. See [`LICENSE`](LICENSE) and [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
