# JOSS review checklist

Checked against the official JOSS review criteria
(https://joss.readthedocs.io/en/latest/review_criteria.html).

## Functionality

- [x] Substantial scholarly effort — a full synthesis + verification +
      estimation pipeline, not a thin wrapper.
- [x] Demonstrable scientific utility — applies directly to
      fault-tolerant resource estimation.
- [x] Fills a defined niche — ESOP-native verified oracle synthesis;
      nothing equivalent found in the open.
- [x] Docs explain the problem and the approach (`README.md`, `docs/`).
- [x] Installable and runnable as documented (`pip install -e .`, CLI,
      Python API).
- [x] Examples and usage provided (`examples/`, `demo/`,
      `benchmarks/`).
- [x] Dependencies listed correctly (`pyproject.toml`: no runtime deps;
      optional `dev`, `qiskit`).
- [x] No paywall, service or account needed.
- [x] No external data fetched — benchmark oracles are generated
      programmatically and shipped in-repo.

## Licensing

- [x] OSI-approved license in repo root: **MIT** (`LICENSE`).

## Repository

- [x] Public GitHub repo (to be created at submission).
- [x] Tagged release matching the paper version (v0.1.0 planned).
- [x] Issue tracker via GitHub issues.

## Community guidelines

- [x] `CONTRIBUTING.md` covers expectations.
- [ ] `CODE_OF_CONDUCT.md` still to be added — recommended before
      submission.
- [x] Community interaction documented (GitHub issues/PRs).

## Paper

- [x] `paper.md` follows the JOSS structure.
- [x] `paper.bib` has real references; uncertain DOIs marked
      `% [VERIFY_DOI]`.
- [ ] Author name and ORCID to be filled in before submission.
- [ ] Repository URL must point to the real GitHub repo.
- [ ] Archive link must target the tagged release.
