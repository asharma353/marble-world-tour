import express from "express";
import path from "path";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const app = express();
const PORT = 3200;

app.use(express.static(__dirname));
app.use("/splats", express.static(path.join(__dirname, "..", "spz-files")));

app.listen(PORT, () => {
  console.log(`Splat Video Stitcher running at http://localhost:${PORT}`);
});
