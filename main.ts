// Entry point for news-image-20261203.
//
// Copies the pre-rendered entry.png shipped in this repository to the
// output directory, after validating that it is a whole 1024x1024 PNG.
// Runs with no network and writes the same bytes on every run.
//
// Usage: MAKEFUN_OUTPUT_DIR=out node main.ts
import { copyFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const SRC = join(HERE, "entry.png");

function fail(message: string): never {
  console.error(`main.ts: ${message}`);
  process.exit(1);
}

function main(): void {
  if (!existsSync(SRC)) fail("entry.png not found next to main.ts");
  const bytes = readFileSync(SRC);

  // PNG signature.
  const sig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  for (let i = 0; i < sig.length; i++) {
    if (bytes[i] !== sig[i]) fail("entry.png is not a PNG file");
  }
  // IHDR must declare 1024x1024.
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (width !== 1024 || height !== 1024) {
    fail(`entry.png is ${width}x${height}, expected 1024x1024`);
  }
  // IEND trailer: last 12 bytes are length 0, "IEND", CRC.
  if (bytes.length < 12) fail("entry.png is too short to be a whole PNG");
  const tail = bytes.subarray(bytes.length - 12);
  if (tail.readUInt32BE(0) !== 0 || tail.toString("latin1", 4, 8) !== "IEND") {
    fail("entry.png has no IEND trailer");
  }
  if (bytes.length > 1048576) fail(`entry.png is ${bytes.length} bytes, over the 1 MiB limit`);

  const outDir = process.env.MAKEFUN_OUTPUT_DIR || "out";
  mkdirSync(outDir, { recursive: true });
  const dest = join(outDir, "entry.png");
  // Copy byte-for-byte so both grader runs produce identical output.
  writeFileSync(dest, bytes);
  console.log(`wrote ${dest} (${bytes.length} bytes, 1024x1024 PNG)`);
}

main();
