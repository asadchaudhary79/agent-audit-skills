# FastAPI pack (also Starlette and Flask)

- **Auth on every router:** list each `APIRouter` and `include_router` with its `dependencies=[...]`.
  Routes without `Depends(current_user)` (or a router-level dependency) are public. Check that
  "list" routes filter by the caller and that `/{id}` routes check ownership (IDOR).
- **Tokens:** `jwt.decode` with `options={"verify_signature": False}`, without `algorithms=[...]`, or
  with a secret that has a default in `os.getenv("JWT_SECRET", "...")`. Long-lived tokens with no
  revocation.
- **Request models:** handlers that take `dict`, `Body(...)` of `dict`, or `await request.json()`
  instead of a Pydantic model. Models with `extra = "allow"`, or writable `owner_id`, `role`,
  `is_admin`, `price`. `for k, v in data.items(): setattr(obj, k, v)` is mass assignment.
- **SQL:** `text(f"...")`, `session.execute(f"...")`, `.filter(text(...))` with user input. Use bound
  parameters (`text("... :q").bindparams(q=q)`) or the ORM.
- **Files and processes:** `FileResponse(os.path.join(DIR, name))` without `Path.resolve()` and a
  base-folder check; `subprocess.run(..., shell=True)` with formatted strings; `yaml.load` /
  `pickle.loads` on uploaded or posted data.
- **Outbound calls:** `requests` / `httpx` with a URL from the request (SSRF, block private ranges and
  `169.254.169.254`); `verify=False`; no `timeout=`.
- **App setup:** `FastAPI(debug=True)`; `CORSMiddleware` with `allow_origins=["*"]` and
  `allow_credentials=True`; exception handlers that return `traceback.format_exc()` or `str(exc)`;
  `/docs` and `/openapi.json` public in production when the API is private.
- **Async:** blocking calls (`requests`, `time.sleep`, sync DB drivers) inside `async def` routes stall
  the event loop. Use `httpx.AsyncClient` / an async driver, or a plain `def` route.
- **Background work:** `BackgroundTasks` or Celery tasks that charge or send email without an
  idempotency key; secrets passed as task arguments (they are stored in the broker).
- **Templates:** Jinja2 `Environment(autoescape=False)` or `|safe` / `Markup()` on user content.
- **Rate limits:** login, password reset and OTP routes without `slowapi` or a gateway limit.
