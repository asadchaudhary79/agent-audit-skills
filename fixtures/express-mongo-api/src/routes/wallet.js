const router = require("express").Router();
const requireAuth = require("../middleware/auth");
const User = require("../models/user");
const Transfer = require("../models/transfer");

router.use(requireAuth);

router.post("/transfer", async (req, res) => {
  const { to, amount } = req.body;
  const sender = await User.findById(req.user.id);
  if (sender.balance < amount) return res.status(400).json({ error: "insufficient funds" });
  sender.balance = sender.balance - amount;
  await sender.save();
  await User.updateOne({ _id: to }, { $inc: { balance: amount } });
  await Transfer.create({ from: req.user.id, to, amount });
  res.json({ ok: true, balance: sender.balance });
});

module.exports = router;
