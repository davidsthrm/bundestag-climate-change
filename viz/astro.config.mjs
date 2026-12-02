import { fileURLToPath } from "node:url";
import { defineConfig } from "astro/config";

// Served at davidsthrm.github.io/bundestag-climate-change/viz/ (the project hub owns the site root, #31).
// The data comes from ../results (src/data/load.js), so the dev server may read the repo root.
export default defineConfig({
  base: "/bundestag-climate-change/viz",
  vite: { server: { fs: { allow: [fileURLToPath(new URL("..", import.meta.url))] } } },
});
