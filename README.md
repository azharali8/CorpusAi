# CorpusAI — An Open-Source Research Engineering Framework

CorpusAI is an open-source research engineering framework for reproducible web data collection, deterministic extraction, incremental crawling, provenance-preserving archival, and offline replay.

## Overview

Web corpora change over time and break downstream reproducibility. CorpusAI captures portal pages and assets into WARC/WACZ archives, tracks crawl state across baseline and incremental runs, and verifies packaged outputs with cryptographic manifests.

## Capabilities

- **Baseline & incremental crawling**: `robots.txt` checks, bounded retries, and budget/anomaly exit codes.
- **WARC/WACZ archival & offline replay**: Loopback-only (`127.0.0.1`) headless browser isolation.
- **Integrity & path safety**: Streaming MD5/SHA-256 manifests and canonical path containment (`resolve_contained_path()`).
- **Durable storage & deposit**: Local locking/state, AWS S3 lease/CAS coordination, and SQLite/SQLAlchemy deposit tracking.

## Getting started

**Prerequisites:** Python `>=3.11,<3.14` and [`uv`](https://docs.astral.sh/uv/).

```bash
uv sync --extra test
uv run python -m src.corpusai_run --portal wordpress-news --mode baseline --dry-run
```

## Usage

```bash
uv run python -m src.corpusai_run --portal wordpress-news --mode baseline
uv run python -m src.corpusai_run --portal wordpress-news --mode incremental
uv run python -m src.corpusai_run --portal wordpress-news --mode incremental --storage-backend s3 --s3-bucket my-bucket --s3-prefix corpusai/
```

Run `uv run python -m src.corpusai_run --help` for all CLI flags.

## Configuration

- **Portal configs**: `PORTAL_CONFIGS` in `src/corpusai_run.py`.
- **Environment variables**: `CORPUSAI_BROWSER_PATH` (optional Chromium/Edge path for replay) and standard AWS credentials for `--storage-backend=s3`.

## Architecture

- `src/corpusai_run.py`: CLI entrypoint and run orchestration.
- `src/archive/`: Catalog, packaging, incremental state, and `DepositMetadata`.
- `src/crawling_logic/`: Discovery, visit, graph, and navigation policies.
- `src/extraction/`: Downloading, HTML preprocessing, extraction, and rule repair.
- `src/replay/`: WARC/WACZ utilities, offline replay server, and validation.
- `src/storage/`: Local/S3 storage backends and SQLite/SQLAlchemy persistence.
- `src/utils/`: Browser isolation, streaming crypto, manifests, paths, and serialization.
- `src/zenodo_stuff/`: Zenodo deposit client, orchestrator, and registry.

## Development

```bash
uv run python -m pytest tests/ --tb=short
uv run python -m compileall -q src tests
```

## Project status and license

CorpusAI (`0.1.0`) is actively developed; live S3 integration tests (`tests/integration/test_live_s3_storage.py`), Zenodo sandbox deposit orchestration, and headless browser replay (`tests/test_browser_replay.py`) are optional or environment-dependent. Licensed under Apache-2.0 ([`LICENSE`](LICENSE), [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)).
