# Implementation Notes

## Assumptions

- The initial implementation keeps the backend dependency-light while preserving
  FastAPI-style route boundaries and Pydantic-style schema validation semantics.
- Persistence uses in-memory repositories plus record conversion helpers so the
  domain, API, and tests can run before a database driver is selected.
- GUI scope is status inspection, dependency visualization, loop indicators, and
  nested-flow expansion. Graphical authoring is intentionally out of scope.

## Verification

```powershell
pytest backend/tests
npm --prefix frontend test
npm --prefix frontend run typecheck
```

## Success Criteria Mapping

- Flow definition validation covers representative flexible graphs, loops,
  nested flows, and accidental cycle rejection.
- Flow run services persist run and node state through repository snapshots.
- Graph status contracts expose status, dependency condition, loop, and subflow
  payloads for GUI inspection.
