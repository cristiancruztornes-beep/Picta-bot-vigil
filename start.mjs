// Launcher: compila el frontend (dist/) si falta y luego arranca server.js
import { existsSync } from "fs";
import { execSync } from "child_process";

if (!existsSync("dist/index.html")) {
  console.log("[start] dist/ no existe, compilando frontend con vite...");
  execSync("npx vite build", { stdio: "inherit" });
}
await import("./server.js");
