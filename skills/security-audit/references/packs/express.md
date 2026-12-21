# Express / Node API pack (also NestJS)

- **Middleware order:** auth middleware registered after the routes it should protect, or only on
  some routers; `app.use('/admin', ...)` guard missing on nested routers. List every router and its
  guards (route × guard matrix).
- **Ownership:** handlers using `req.params.id` / `req.body.userId` instead of `req.user.id` → IDOR.
- **Mass assignment:** `Model.create(req.body)`, `findByIdAndUpdate(id, req.body)`,
  `Object.assign(user, req.body)`.
- **Validation:** no schema validation (zod/joi/class-validator with `whitelist: true,
  forbidNonWhitelisted: true` in NestJS) on bodies, especially numbers and arrays.
- **JWT:** `jwt.verify` without `algorithms: ['HS256']`/`['RS256']`; `jwt.decode` used for auth;
  secrets with fallbacks; long-lived tokens without revocation; tokens in `localStorage` on the web
  client.
- **Body parsing:** no size limit on `express.json()`; `express.raw` needed for webhook signatures
  (and only on that route).
- **Security middleware:** `helmet()`; `cors()` with `origin: true` or `*` plus `credentials: true`;
  `express-rate-limit` keyed on `req.ip` with `trust proxy` set correctly (otherwise it uses the
  proxy IP or a spoofable header).
- **Errors:** default error handler returning `err.stack`/`err.message` in production; async
  handlers without error propagation (Express 4) crashing the process or hanging requests.
- **Sessions:** `express-session` with the default MemoryStore in production, weak `secret`,
  cookies without `secure`, `httpOnly`, `sameSite`.
- **File handling:** `res.sendFile(req.query.path)` / `path.join(dir, userInput)` traversal;
  multer without limits or file type checks.
- **Child processes:** `exec`/`execSync` with interpolated input (command injection); prefer
  `execFile` with argument arrays.
