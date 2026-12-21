const jwt = require("jsonwebtoken");
const config = require("../config");

module.exports = function requireAuth(req, res, next) {
  const token = (req.headers.authorization || "").replace("Bearer ", "");
  try {
    req.user = jwt.verify(token, config.jwtSecret, { algorithms: ["HS256", "none"] });
    next();
  } catch (e) {
    res.status(401).json({ error: "unauthorized" });
  }
};
