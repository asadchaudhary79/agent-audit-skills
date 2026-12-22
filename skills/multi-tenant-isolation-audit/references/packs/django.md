# Django pack

## Settings
- `DEBUG = True` reachable in production; `ALLOWED_HOSTS = ['*']`; `SECRET_KEY` hard-coded or with
  a fallback default; settings split so production can silently import dev settings.
- `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, `SECURE_HSTS_SECONDS`,
  `SECURE_PROXY_SSL_HEADER` only when the proxy sets it. Run `python manage.py check --deploy`
  (offline, read-only) and include its output.
- `CORS_ALLOW_ALL_ORIGINS = True` with `CORS_ALLOW_CREDENTIALS = True`.

## Authorization
- Function views missing `@login_required` / `@permission_required`; class views missing
  `LoginRequiredMixin` / `PermissionRequiredMixin`; DRF views with `permission_classes = [AllowAny]`
  or relying on the global default.
- Querysets not scoped to the user: `Model.objects.get(pk=pk)` in views/serializers → IDOR. DRF
  `get_queryset()` must filter by `request.user`.
- DRF serializers with `fields = '__all__'` or writable `is_staff`/`role`/`owner` fields
  (mass assignment); `read_only_fields` missing.
- Admin: exposed at `/admin/` with weak passwords and no MFA/IP restriction (note).

## Injection & XSS
- `raw()`, `extra()`, `cursor.execute()` with f-strings/`%` formatting.
- `mark_safe`, `|safe`, `format_html` misuse, `{% autoescape off %}` with user content.
- `@csrf_exempt` on state-changing views. A webhook may be exempt only when it verifies a signature
  (`stripe.Webhook.construct_event`, `hmac.compare_digest`).

## Data
- `FloatField` for money (use `DecimalField`); `null=True` on `CharField`; missing `unique=True` /
  `UniqueConstraint`; `on_delete=CASCADE` on payments/audit.
- Migrations: `RunPython` without reverse; data migrations touching large tables without batching.
- File uploads to `MEDIA_ROOT` served by Django in production; no size/type validation.

## Async/Celery
- Tasks that charge or send messages without idempotency keys; `acks_late` + retries causing
  duplicates; secrets in task arguments (stored in the broker).

## Passwords and secrets
- Custom user models hashing with `hashlib.md5`/`sha256` instead of `make_password` /
  `set_password`; `PASSWORD_HASHERS` putting a fast hasher first.
- `SECRET_KEY` as a literal in `settings.py` (or `django-insecure-...` left from `startproject`).
- `ALLOWED_HOSTS = ["*"]` lets an attacker poison password-reset links through the Host header.
