const router = require("express").Router();
const path = require("path");
const { exec } = require("child_process");
const requireAuth = require("../middleware/auth");

router.use(requireAuth);

router.get("/download", (req, res) => {
  res.sendFile(path.join(__dirname, "../../uploads", req.query.name));
});

router.post("/thumbnail", (req, res) => {
  exec(`convert uploads/${req.body.file} -resize 200x200 thumbs/${req.body.file}`, (err) => {
    if (err) return res.status(500).json({ error: "failed" });
    res.json({ ok: true });
  });
});

module.exports = router;
