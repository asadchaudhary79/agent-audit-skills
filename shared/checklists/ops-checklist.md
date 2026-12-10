# DevOps, CI/CD & Observability Checklist

Review from repository configuration only. Never deploy, never change infrastructure, never call cloud
APIs that modify state.

## O1. Local setup reality check

Can a new developer run the project from the README alone? List the actual steps needed, required
tools and versions, missing env vars, seed steps, and every gap you hit.

## O2. CI pipeline

- Steps present: install, lint, type-check, test, build, audit, deploy. Which are missing?
- Required checks / branch protection (if visible); CI duration hot spots.
- Secrets handling in CI: secrets echoed to logs, secrets available to fork PRs,
  `pull_request_target` with checkout of PR code, `permissions:` too broad (default write).
- Third-party actions pinned to a commit SHA (not a mutable tag)?
- Caching correctness; artifacts containing secrets or `.env`.

## O3. Environments & releases

Dev/staging/prod separation; preview deployments (do previews use production data or keys?); how
deploys happen (manual/CI/platform); rollback path; database migration step in deploy; feature flags.

## O4. Containers & infrastructure as code

- Dockerfile: multi-stage, non-root `USER`, pinned base image (digest or exact tag), minimal image,
  `.dockerignore` excludes `.env`/`.git`/`node_modules`, no secrets in `ARG`/`ENV`/layers, `HEALTHCHECK`.
- docker-compose: exposed ports bound to `0.0.0.0`, default passwords, DB/admin UIs exposed.
- Kubernetes/Terraform/Pulumi/Dokploy/Vercel/Netlify config: public buckets, open security groups,
  privileged pods, missing resource limits, secrets in plain manifests.

## O5. Observability

- Structured logging; log levels; request ids/correlation.
- Error tracking (Sentry etc.) wired on server and client; source maps uploaded privately.
- Metrics, tracing, uptime/health checks, alerting (who gets paged?).
- Audit logs for admin actions, permission changes and money moves.
- PII/secrets/tokens in logs or error payloads.

## O6. Resilience & data safety

Backups and restore drills (from docs), timeouts and retries on outbound calls, graceful shutdown,
queue retry/dead-letter, rate limiting at the edge, dependency on a single region/provider.

## Output

`OPS-` findings in the standard template, a CI pipeline table (`step | present | blocking? | notes`),
and a "first-day developer setup" section with verified steps.
