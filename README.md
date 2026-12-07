# CleanLead AI
Prototype for US residential cleaning companies (2–10 workers). Synthetic training data, not validated on real customers.
## Run
Install Docker Desktop with Compose, start it, open terminal in this folder and run `docker compose up --build`. Wait for train to finish and app to start. Open http://localhost:8000 and MLflow at http://localhost:5000. API docs at /docs. Register two accounts and test scoring/history. Stop with Ctrl+C. `docker compose down` preserves volumes; `docker compose down -v` deletes all data.
## Tests
`docker compose run --rm --no-deps app pytest -q`. CI runs on push and pull request. Configure branch protection manually to require Tests. Tests use a fake model for isolation; manually verify real registry startup separately.
## Deployment
Publish landing/ via GitHub Pages or Vercel (static). Replace illustrative demo with a real recording after local verification. Do not expose local registry or app publicly without HTTPS, secrets, rate limits and production hardening. Plans are self-selected for demo; no billing. SQLite uses transactional quotas and account scoped queries.
## Monitoring
/monitor returns daily PSI for quote amount vs synthetic baseline and accuracy on recorded outcomes. Minimum 100 observations before interpreting PSI. Accuracy is unavailable until labels are recorded. Availability target 99% successful valid predictions monthly; measure via external HTTP monitoring (not installed). Quality target 70% accuracy on at least 100 labeled leads monthly, provisional. Alert rules in project PDF; not automated. No claims of real business lift.
## Evidence
Capture actual Docker startup, MLflow metrics/version, two-account isolation, successful CI and deliberately failing CI on a separate branch (then fix). No evidence is fabricated. GitHub publishing and video recording are manual.
