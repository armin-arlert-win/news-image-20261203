// main.ts — news-image-20261203
// Copies the pre-rendered entry.png into $MAKEFUN_OUTPUT_DIR.
// Node stdlib only, no network. The image is rendered by draw.py;
// this file only moves bytes, so two runs are byte-identical.

import { copyFileSync, mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "out";
mkdirSync(outDir, { recursive: true });
copyFileSync(join(here, "entry.png"), join(outDir, "entry.png"));
const written = statSync(join(outDir, "entry.png"));
console.log("copied entry.png to " + outDir + " (" + written.size + " bytes)");
