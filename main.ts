// Hand-in program for news-image-20261203 (Node 22, no dependencies).
// Copies the repository's entry.png to the output directory, validating
// it first: PNG signature, 1024x1024 dimensions from the IHDR chunk,
// whole file, at most 1 MiB. Deterministic: same input, same output bytes.
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";

const MAX_BYTES = 1024 * 1024;
const EXPECTED_WIDTH = 1024;
const EXPECTED_HEIGHT = 1024;

function checkPng(buf: Buffer): void {
  const signature = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
  if (buf.length < 33 || !buf.subarray(0, 8).equals(signature)) {
    throw new Error("entry.png is not a PNG file");
  }
  if (buf.subarray(12, 16).toString("latin1") !== "IHDR") {
    throw new Error("entry.png has no IHDR chunk where one is expected");
  }
  const width = buf.readUInt32BE(16);
  const height = buf.readUInt32BE(20);
  if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
    throw new Error(`entry.png is ${width}x${height}, expected 1024x1024`);
  }
  if (buf.length > MAX_BYTES) {
    throw new Error(`entry.png is ${buf.length} bytes, over the 1 MiB cap`);
  }
  const trailer = Buffer.from([0x49, 0x45, 0x4e, 0x44, 0xae, 0x42, 0x60, 0x82]);
  if (!buf.subarray(buf.length - 8).equals(trailer)) {
    throw new Error("entry.png has no IEND trailer: file looks truncated");
  }
}

async function main(): Promise<void> {
  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "output";
  const png = await readFile(new URL("./entry.png", import.meta.url));
  checkPng(png);
  await mkdir(outDir, { recursive: true });
  await writeFile(join(outDir, "entry.png"), png);
  console.log(`wrote ${join(outDir, "entry.png")} (${png.length} bytes)`);
}

await main();
