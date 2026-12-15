# OpsGuardian Automated Test Results

## Test Summary

- Total tests: 20
- Passed: 20
- Failed: 0
- Statement coverage: 95.50%
- Minimum coverage threshold: 80%
- Execution time: 1.22 seconds
- Quality gate: PASSED

## Coverage by Module

| Module | Coverage |
|---|---|
| cache.py | 94% |
| config.py | 100% |
| database.py | 81% |
| main.py | 100% |
| metrics.py | 100% |
| models.py | 100% |
| schemas.py | 100% |
| transactions.py | 94% |

## Testing Strategy

- API endpoint testing
- Database integration testing
- Input validation testing
- Dependency failure simulation
- Redis fallback testing
- Database exception handling
- Application health and readiness testing

## Known Issues

Starlette TestClient dependency deprecation warning.
All tests currently pass. Dependency compatibility
will be reviewed before upgrading.

## Quality Gate Command

python -m pytest application/tests/ \
  --cov=application.api \
  --cov-report=term-missing \
  --cov-fail-under=80 \
  -v
