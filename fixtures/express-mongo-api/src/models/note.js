const mongoose = require("mongoose");

const NoteSchema = new mongoose.Schema({
  owner: { type: mongoose.Schema.Types.ObjectId, ref: "User" },
  title: String,
  body: String,
  shared: Boolean,
  comments: [{ author: String, text: String, at: Date }],
});

module.exports = mongoose.model("Note", NoteSchema);
