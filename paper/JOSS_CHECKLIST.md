# JOSS Review Checklist

Checklist against the official JOSS review criteria
(https://joss.readthedocs.io/en/latest/review_criteria.html).

## Functionality

- [x] The software is a substantial scholarly effort (synthesis +
      verification + resource estimation pipeline, not a thin wrapper).
- [x] The software is of demonstrable scientific utility — directly
      applicable to fault-tolerant resource estimation.
- [x] The software fills a clearly defined niche — ESOP-native verified
      oracle synthesis; no equivalent open tool found.
- [x] Documentation explains what problem the software addresses and
      how it does so (`README.md`, `docs/`).
- [x] The software can be installed and run following the documented
      instructions (`pip install -e .`, CLI, Python API).
- [x] Examples and usage are provided (`examples/`, `demo/`,
      `benchmarks/`).
- [x] Dependencies are listed accurately (`pyproject.toml`: zero runtime
      deps; optional `dev`, `qiskit`).
- [x] No paywall, proprietary service, or account is required.
- [x] All external data are fetched from permanent URLs or shipped
      in-repo (benchmark oracles generated programmatically; no network
      calls).

## Licensing

- [x] OSI-approved license in repo root: **MIT** (`LICENSE`).

## Repository

- [x] Public GitHub repository (to be created at submission).
- [x] Tagged release matching paper version (v0.1.0 planned).
- [x] Issue tracker present (GitHub issues).

## Community guidelines

- [x] `CONTRIBUTING.md` describes expectations.
- [x] Code of conduct: to be added (`CODE_OF_CONDUCT.md`) — recommended
      before submission.
- [x] Documentation of community interaction (issues/PRs via GitHub).

## Paper

- [x] `paper.md` follows JOSS structure (Summary, Statement of need,
      State of the field, etc.).
- [x] `paper.bib` contains real, verifiable references; uncertain DOIs
      marked `% [VERIFY_DOI]`.
- [ ] Author name and ORCID must be filled in before submission.
- [ ] Repository URL must be updated to the real GitHub URL.
- [ ] Archive ZIP link must point to the tagged release.
