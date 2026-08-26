# GitHub Publication Checklist

## Automated / repository checks

- [x] No `.env` files are included in the release archive.
- [x] No production API keys are committed.
- [x] No production JWT secret is committed.
- [x] No database password is hard-coded in Docker Compose.
- [x] Local SQLite database files are excluded from the release archive.
- [x] Generated frontend build output is excluded.
- [x] Python caches and pytest caches are excluded.
- [x] Synthetic benchmark data can be regenerated from the seed script.
- [x] Third-party dependencies are referenced through package manifests.
- [x] MIT license is included for project source code.
- [x] Rights and synthetic-data notice is included.
- [x] README contains placeholder environment values only.
- [x] Docker Compose requires secrets from the environment.
- [x] Production JWT configuration requires an explicit strong secret.

## Required local verification before a public push

- [ ] Install backend dependencies in a clean environment.
- [ ] Run the complete backend test suite and confirm it passes.
- [ ] Install frontend dependencies in a clean environment.
- [ ] Run the frontend production build and confirm it passes.
- [ ] Start the application and verify authentication and core pages.
- [ ] Run the benchmark seed and verify the synthetic data.
- [ ] Review `git status` and staged files before every public push.
- [ ] Confirm no personal information, private credentials, service tokens, or
      unlicensed copied third-party source is present.
