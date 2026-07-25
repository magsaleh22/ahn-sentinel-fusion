## Scaffolding (2026-07-25)
Repo uses a **flat layout**: `flow.py`, `__init__.py`, and `stages/` sit
directly at repo root — no `src/` folder, no `ahn_sentinel_fusion/` package
subfolder. Reasoning: the repo already lives under a personal `sandbox/` path
on disk, which is unrelated to and shouldn't leak into in-repo package
structure or naming; a flat layout was simplest and was the explicit choice
over a `src/`-layout or namespaced package. `pyproject.toml` uses the
`setuptools` backend (`py-modules = ["flow"]`, `packages = ["stages"]`) to
support this layout, in place of the initially-tried `hatchling` backend
(which expects a single importable package directory). Stage functions are
skeletons only (`NotImplementedError`), chained into a Prefect flow.