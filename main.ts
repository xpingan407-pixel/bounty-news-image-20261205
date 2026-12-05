import { copyFile, open } from 'node:fs/promises';
import { join } from 'node:path';

const source = new URL('./entry.png', import.meta.url);
const output = join(process.env.MAKEFUN_OUTPUT_DIR ?? '/output', 'entry.png');
const file = await open(source, 'r');
let header;
let size;
try {
  const stat = await file.stat();
  size = stat.size;
  header = Buffer.alloc(24);
  await file.read(header, 0, 24, 0);
} finally {
  await file.close();
}
if (size > 1048576) {
  console.error('size');
} else if (!header.subarray(0, 8).equals(Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]))) {
  console.error('magic');
} else if (header.readUInt32BE(16) > 1024) {
  console.error('width');
} else if (header.readUInt32BE(20) > 1024) {
  console.error('height');
}
await copyFile(source, output);
