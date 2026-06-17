import express from "express";
import path from "path";
import fs from "fs";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const app = express();
const PORT = 3200;
const SPLAT_DIR = path.join(__dirname, "..", "spz-files");

app.use(express.static(__dirname));
app.use("/splats", express.static(SPLAT_DIR));

// Auto-discover every generated splat. Drop any .spz into spz-files/ and it
// appears in the gallery — no code changes needed.
app.get("/api/worlds", (_req, res) => {
  let files = [];
  try {
    files = fs.readdirSync(SPLAT_DIR).filter((f) => f.toLowerCase().endsWith(".spz"));
  } catch {
    return res.json([]);
  }
  const worlds = files.sort().map((f) => ({
    file: "/splats/" + encodeURIComponent(f),
    name: f
      .replace(/\.spz$/i, "")
      .replace(/\s*\(\d+\)$/, "")
      .replace(/^Medieval\s+/i, "")
      .trim(),
  }));
  res.json(worlds);
});

app.listen(PORT, () => console.log(`Splat gallery running at http://localhost:${PORT}`));
