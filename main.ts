import { copyFile, mkdir } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const destination = process.env.MAKEFUN_OUTPUT_DIR || '/output';
const outputPath = join(destination, 'entry.png');
try {
  await mkdir(destination, { recursive: true });
  await copyFile(join(dirname(fileURLToPath(import.meta.url)), 'entry.png'), outputPath);
} catch (error) {
  console.error(`Unable to copy the committed image to ${outputPath}:`, error instanceof Error ? error.message : String(error));
  process.exitCode = 1;
}
