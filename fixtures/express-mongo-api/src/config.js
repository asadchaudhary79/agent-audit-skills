module.exports = {
  mongoUri: process.env.MONGO_URI || "mongodb+srv://notes_admin:fixture-mongo-pass@cluster0.example.invalid/notes",
  jwtSecret: process.env.JWT_SECRET || "dev-secret",
  sessionSecret: "keyboard cat",
  port: process.env.PORT || 4000,
};
