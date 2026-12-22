# MongoDB / Mongoose pack

- **Operator injection:** filters built from `req.body`/`req.query` objects let attackers send
  `{"$ne": null}`, `{"$gt": ""}`, `{"$regex": ".*"}` (login bypass, data dump). Cast to strings or
  validate types; Mongoose `sanitizeFilter: true` or `mongo-sanitize`. `$where` / `mapReduce` with
  user input = code injection.
- **Ownership:** `findById(req.params.id)` without `owner: req.user.id` → IDOR. Same for
  `findOneAndUpdate`/`deleteOne`.
- **Mass assignment:** schemas without `strict` handling or explicit field picking; `role`,
  `isAdmin`, `balance` writable through `create(req.body)` / `$set: req.body`.
- **Over-fetching:** returning full documents (password hashes, tokens). Use `select('-password')`
  or `toJSON` transforms; `select: false` on sensitive fields.
- **Schema design:** unbounded arrays in documents (embedded comments/logs) hitting the 16 MB
  limit; missing indexes on query fields; missing `unique: true` (and the index actually built);
  money as `Number` (floating point) — use `Decimal128` or integer cents.
- **Transactions:** multi-document money/stock updates without a session transaction or atomic
  conditional updates (`updateOne({_id, status: 'pending'}, {$set: ...})` + check `modifiedCount`).
- **Connection:** URI with credentials committed; `tls=false` to a remote cluster; Atlas IP access
  list `0.0.0.0/0` (note); app user with `dbAdmin`/`root` role instead of `readWrite` on one DB.
- **Regex search:** user input in `$regex` without escaping (ReDoS and broad matches); add length
  limits.
