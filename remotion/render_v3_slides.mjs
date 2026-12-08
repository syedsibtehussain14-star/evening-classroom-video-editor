import path from 'node:path';
import fs from 'node:fs';
import { execFileSync } from 'node:child_process';
import { bundle } from '@remotion/bundler';
import { openBrowser, renderFrames, selectComposition } from '@remotion/renderer';

const PLAN_PATH = path.resolve('..', '.cache', 'v3_cues_synced.json');
const TMP_ROOT = path.resolve('..', '.cache', 'v3_remotion_frames');

function findBrowserExecutable() {
  const candidates = [
    process.env.CHROME_PATH,
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
  ].filter(Boolean);
  return candidates.find((p) => fs.existsSync(p));
}

function encodeFramesWithSystemFfmpeg(framesDir, outFile, codec, totalFrames) {
  const imgs = fs.readdirSync(framesDir).filter((f) => f.endsWith('.png') || f.endsWith('.jpeg') || f.endsWith('.jpg')).sort();
  if (imgs.length === 0) {
    throw new Error(`No frame images emitted in ${framesDir}`);
  }
  const m = imgs[0].match(/^(.*?)(\d+)\.(png|jpeg|jpg)$/);
  if (!m) {
    throw new Error(`Unexpected frame filename pattern: ${imgs[0]}`);
  }
  const prefix = m[1];
  const digits = m[2].length;
  const ext = m[3];
  const startNum = parseInt(m[2], 10);
  const pattern = digits > 1 && imgs[0].includes('0'.repeat(digits - 1))
    ? `${prefix}%0${digits}d.${ext}`
    : `${prefix}%d.${ext}`;
  const inputPattern = path.join(framesDir, pattern);

  if (codec === 'prores') {
    execFileSync(
      'ffmpeg',
      [
        '-y', '-hide_banner', '-loglevel', 'error',
        '-framerate', '30',
        '-start_number', String(startNum),
        '-i', inputPattern,
        '-frames:v', String(totalFrames),
        '-c:v', 'prores_ks',
        '-profile:v', '4444',
        '-pix_fmt', 'yuva444p10le',
        '-an',
        outFile,
      ],
      { stdio: 'inherit' }
    );
  } else {
    execFileSync(
      'ffmpeg',
      [
        '-y', '-hide_banner', '-loglevel', 'error',
        '-framerate', '30',
        '-start_number', String(startNum),
        '-i', inputPattern,
        '-frames:v', String(totalFrames),
        '-vf', 'format=yuv420p',
        '-c:v', 'h264_mf',
        '-rate_control', 'u_vbr',
        '-quality', '90',
        '-b:v', '12M',
        '-color_primaries', 'bt709',
        '-color_trc', 'bt709',
        '-colorspace', 'bt709',
        '-an',
        outFile,
      ],
      { stdio: 'inherit' }
    );
  }
}

async function main() {
  const t0 = Date.now();
  const forceAll = process.argv.includes('--force');
  const plan = JSON.parse(fs.readFileSync(PLAN_PATH, 'utf-8'));
  const jobs = plan.remotion_jobs;

  fs.mkdirSync(TMP_ROOT, { recursive: true });
  console.log(`Bundling Remotion for ${jobs.length} v3 definition & overview slides...`);
  const serveUrl = await bundle({
    entryPoint: path.resolve('src/index.ts'),
  });

  const browserExec = findBrowserExecutable();
  const gpuOpts = { gl: 'angle' };
  const browser = await openBrowser('chrome', {
    ...(browserExec ? { browserExecutable: browserExec } : {}),
    chromiumOptions: gpuOpts,
  });

  try {
    for (const job of jobs) {
      fs.mkdirSync(path.dirname(job.outputFile), { recursive: true });
      if (!forceAll && fs.existsSync(job.outputFile) && fs.statSync(job.outputFile).size > 30_000) {
        console.log(`  [skip] ${job.id} (${job.durationInFrames}f)`);
        continue;
      }

      const jt0 = Date.now();
      const jobFramesDir = path.join(TMP_ROOT, job.id);
      fs.rmSync(jobFramesDir, { recursive: true, force: true });
      fs.mkdirSync(jobFramesDir, { recursive: true });

      const comp = await selectComposition({
        serveUrl,
        id: job.compositionId,
        inputProps: job.inputProps,
        puppeteerInstance: browser,
      });
      const sizedComp = { ...comp, durationInFrames: job.durationInFrames };

      const isAlpha = job.codec === 'prores';
      await renderFrames({
        composition: sizedComp,
        serveUrl,
        puppeteerInstance: browser,
        outputDir: jobFramesDir,
        imageFormat: isAlpha ? 'png' : 'jpeg',
        ...(isAlpha ? {} : { jpegQuality: 95 }),
        inputProps: job.inputProps,
        chromiumOptions: gpuOpts,
        concurrency: isAlpha ? 4 : 6,
        onStart: () => {},
        onFrameUpdate: () => {},
        logLevel: 'error',
      });

      encodeFramesWithSystemFfmpeg(jobFramesDir, job.outputFile, job.codec, job.durationInFrames);
      fs.rmSync(jobFramesDir, { recursive: true, force: true });

      console.log(
        `  [ok] ${job.id} (${job.durationInFrames}f = ${(job.durationInFrames / 30).toFixed(2)}s) in ${((Date.now() - jt0) / 1000).toFixed(1)}s`
      );
    }
    console.log(`ALL ${jobs.length} V3 SLIDES RENDERED in ${((Date.now() - t0) / 1000).toFixed(1)}s`);
  } finally {
    await browser.close({ silent: false });
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
