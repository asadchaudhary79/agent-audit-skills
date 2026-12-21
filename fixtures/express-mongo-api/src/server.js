const express = require("express");
const cors = require("cors");
const session = require("express-session");
const mongoose = require("mongoose");
const config = require("./config");

const app = express();
app.use(cors({ origin: true, credentials: true }));
app.use(express.json());
app.use(session({ secret: config.sessionSecret, resave: false, saveUninitialized: true }));

app.get("/health", (req, res) => res.json({ ok: true }));
app.use("/auth", require("./routes/auth"));
app.use("/notes", require("./routes/notes"));
app.use("/wallet", require("./routes/wallet"));
app.use("/files", require("./routes/files"));

app.use((err, req, res, next) => {
  res.status(500).json({ error: err.message, stack: err.stack });
});

mongoose.connect(config.mongoUri).then(() => app.listen(config.port));
