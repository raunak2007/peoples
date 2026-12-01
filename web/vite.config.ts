import { defineConfig } from "vite";
import { resolve } from "node:path";

// `public/tiles` and `public/data` are symlinks into ../data (see README). sirv serves Range
// requests, which PMTiles needs.
export default defineConfig({
  base: "./",
  build: { rollupOptions: { input: { main: resolve(__dirname, "index.html"), methodology: resolve(__dirname, "methodology.html") } } },
  server: { fs: { allow: [".."] } },
  // MapLibre 6 loads its worker with new URL("./maplibre-gl-worker.mjs", import.meta.url); pre-bundling breaks that path.
  optimizeDeps: { exclude: ["maplibre-gl"] },
});
