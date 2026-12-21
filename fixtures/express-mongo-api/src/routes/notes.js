const router = require("express").Router();
const requireAuth = require("../middleware/auth");
const Note = require("../models/note");

router.use(requireAuth);

// List the caller's own notes
router.get("/", async (req, res) => {
  const notes = await Note.find({ owner: req.user.id }).select("title shared").limit(100);
  res.json(notes);
});

router.get("/search", async (req, res) => {
  const notes = await Note.find({ $where: `this.title.includes('${req.query.q}')` });
  res.json(notes);
});

router.get("/:id", async (req, res) => {
  const note = await Note.findById(req.params.id);
  res.json(note);
});

router.put("/:id", async (req, res) => {
  const note = await Note.findByIdAndUpdate(req.params.id, req.body, { new: true });
  res.json(note);
});

module.exports = router;
