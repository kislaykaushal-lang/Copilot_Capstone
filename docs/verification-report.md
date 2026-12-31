# Verification Report

## Status

- **Scope:** T-01 and T-02
- **Verifier:** `verification-agent` on 2026-12-29
- **Verdict:** Pass with reservations. Review finding M1 was reproduced.

## Re-verification After the M1 and M3 Fixes

`verification-agent` re-ran on 2026-12-29. **Verdict: Pass.** The results below replace the
earlier counts and the `GET //` result; the sections after this one describe the first run.

| Check | Result |
| --- | --- |
| `mvn -B clean verify` | `BUILD SUCCESS`; 109 tests, 0 failures, 0 errors, 0 skipped |
| JaCoCo coverage | Lines 174/180 (96.67%); branches 42/53 (79.25%) |
| `GET /`, `GET /error` (packaged jar) | 401 `AUTHENTICATION_FAILED` |
| `GET //`, `GET //foo` | 400 `INVALID_REQUEST`; no ERROR line or stack trace (M1 fixed) |

M3 is fixed: method security is enabled in production configuration. M2, M4, and L1-L6 remain
open and accepted. The 400 responses still lack the security headers that 401 responses have.

## Commands and Results (first run)

| Command | Result |
| --- | --- |
| `mvn -B clean verify` | `BUILD SUCCESS`; 108 tests, 0 failures, 0 errors, 0 skipped |
| `mvn -q -Dtest='common.**,*Error*,*Security*' test` | Exit 0; 7 classes under `common`, 106 tests, 0 failures (the two T-01 smoke tests are outside the filter) |
| `java -jar target/elms-0.0.1-SNAPSHOT.jar --server.port=0` with `curl` probes | Started and was stopped afterwards; no generated password in the log |

| Test class | Tests |
| --- | --- |
| `ErrorCodeTest` | 26 |
| `ErrorHandlingIntegrationTest` | 25 |
| `LogRedactionIntegrationTest` | 7 |
| `LogRedactorTest` | 22 |
| `SecurityContextAuthenticatedContextTest` | 4 |
| `SecurityIntegrationTest` | 18 |
| `ClockConfigurationTest` | 4 |
| `ElmsApplicationTests` | 2 |

JaCoCo line coverage is 165/171 (96.49%); branch coverage is 42/53 (79.25%).

## Runtime Probes (anonymous)

| Request | Status | Note |
| --- | --- | --- |
| `GET /`, `GET /api/leave`, `POST /api/leave`, `GET /error` | 401 | Problem Details with `AUTHENTICATION_FAILED` |
| `GET //foo`, `//foo/bar`, `/a//b`, `/a;x=1` | 400 | `INVALID_REQUEST` |
| `GET //` | **500** | M1: `URI.create` throws in `ProblemDetailErrorController`; each request writes an ERROR stack trace |

The 400 and 500 responses lacked the security headers present on 401 responses.

## Requirements Coverage

| Item | Status | Gap |
| --- | --- | --- |
| NFR-02 least privilege | Partly | No roles or ownership yet; method security only in a test (M3) |
| NFR-02 input validation | Partly | Tested with probe controllers; no real endpoints yet |
| NFR-02 hashed passwords | Not covered | No credentials until T-04 |
| NFR-02 no secrets or leave reasons in logs | Partly | Redaction is pattern-based; L2 gaps untested |
| NFR-02 no internal details in errors | Covered | |
| NFR-03 atomicity and concurrency | Not covered | No entities or transactions yet |
| NFR-06 separation and configuration | Partly | Environment overrides not tried |
| NFR-06 consistent error codes | Covered | `//` has the right format but the wrong status |
| NFR-06 reproducible build | Partly | Versions not pinned (L5); sources are not yet committed |
| NFR-06 80% line coverage | Covered for now | No JaCoCo rule enforces it |
| T-01 build and test discovery | Partly | No clean-checkout run because sources are untracked |
| T-02 consistent validation and errors | Partly | `GET //` |
| T-02 injectable time | Covered | |
