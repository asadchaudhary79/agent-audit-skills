const router = require("express").Router();
const jwt = require("jsonwebtoken");
const User = require("../models/user");
const config = require("../config");

router.post("/register", async (req, res) => {
  const user = await User.create(req.body);
  res.json({ id: user._id });
});

router.post("/login", async (req, res) => {
  const user = await User.findOne({ email: req.body.email, password: req.body.password });
  if (!user) return res.status(401).json({ error: "invalid credentials" });
  const token = jwt.sign({ id: user._id, role: user.role }, config.jwtSecret);
  res.json({ token });
});

module.exports = router;
