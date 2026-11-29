// Render Remotion motion-graphics jobs: node motion/render.mjs jobs.json
// jobs.json = {"public": {"fonts/Anton-Regular.ttf": "/abs/src", ...}, "jobs": [{"comp", "props", "out"}]}
import {bundle} from '@remotion/bundler';
import {renderMedia, selectComposition, ensureBrowser} from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const spec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const pub = fs.mkdtempSync(path.join(os.tmpdir(), 'motion-public-'));
for (const [dest, src] of Object.entries(spec.public || {})) {
  fs.mkdirSync(path.dirname(path.join(pub, dest)), {recursive: true});
  fs.copyFileSync(src, path.join(pub, dest));
}
const browserExecutable = process.env.REMOTION_BROWSER || null;
if (!browserExecutable) await ensureBrowser();
const serveUrl = await bundle({entryPoint: path.join(here, 'src/index.ts'), publicDir: pub});
const conc = Math.max(1, Math.min(8, os.cpus().length));
for (const job of spec.jobs) {
  const t0 = Date.now();
  const composition = await selectComposition({serveUrl, id: job.comp, inputProps: job.props, browserExecutable});
  fs.mkdirSync(path.dirname(job.out), {recursive: true});
  await renderMedia({composition, serveUrl, codec: 'h264', outputLocation: job.out, inputProps: job.props, crf: 18,
    concurrency: conc, browserExecutable, muted: true, imageFormat: 'jpeg', jpegQuality: 92});
  console.log(`${path.basename(job.out)}: ${composition.durationInFrames} frames in ${((Date.now() - t0) / 1000).toFixed(1)} s`);
}
