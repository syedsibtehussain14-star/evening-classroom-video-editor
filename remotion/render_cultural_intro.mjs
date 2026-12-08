import path from 'node:path';
import fs from 'node:fs';
import { execFileSync } from 'node:child_process';
import { bundle } from '@remotion/bundler';
import {
  openBrowser,
  renderMedia,
  selectComposition,
} from '@remotion/renderer';

const INTRO_DIR = path.resolve('..', 'Raw photages', 'Intro Folder');
const SFX_DIR = path.resolve('..', 'Raw photages', 'Sounds', 'Slide opening and closing sounds');
const TMP_VIDEO = path.resolve('..', '.cache', 'intro_raw_video.mp4');
const FINAL_OUT = path.join(INTRO_DIR, 'EveningClassroom_IndiaPakistan_Intro.mp4');

fs.mkdirSync(INTRO_DIR, { recursive: true });
fs.mkdirSync(path.dirname(TMP_VIDEO), { recursive: true });

function findBrowserExecutable() {
  const candidates = [
    process.env.CHROME_PATH,
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome',
    '/usr/bin/chromium',
  ].filter(Boolean);
  return candidates.find((p) => fs.existsSync(p));
}

async function main() {
  const t0 = Date.now();
  console.log('Bundling EveningClassroomCulturalIntro...');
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
    const comp = await selectComposition({
      serveUrl,
      id: 'EveningClassroomCulturalIntro',
      puppeteerInstance: browser,
    });
    await renderMedia({
      composition: comp,
      serveUrl,
      puppeteerInstance: browser,
      codec: 'h264',
      chromiumOptions: gpuOpts,
      concurrency: 4,
      outputLocation: TMP_VIDEO,
      logLevel: 'error',
    });
    console.log('Rendered raw intro video in', ((Date.now() - t0) / 1000).toFixed(1), 's');
  } finally {
    await browser.close({ silent: false });
  }

  // Mix intro_hook_music + bubble pops + whip/wipe transitions cleanly at -14 LUFS
  const music = path.join(SFX_DIR, 'intro_hook_music.wav');
  const pop = path.join(SFX_DIR, 'vector_pop.wav');
  const openSfx = path.join(SFX_DIR, 'slide_open.wav');
  const wipeSfx = path.join(SFX_DIR, 'transition_wipe.wav');

  // Pop timings matching frame numbers / 30fps
  const popTimesMs = [
    270,   // Scene 1 center card
    2530,  // Scene 2 bubble 1
    2860,  // Scene 2 bubble 2
    3200,  // Scene 2 bubble 3
    3530,  // Scene 2 bubble 4
    4700,  // Scene 3 bubble 1
    5030,  // Scene 3 bubble 2
    5300,  // Scene 3 bubble 3
    5630,  // Scene 3 bubble 4
    6700,  // Scene 4 presentation screen
  ];

  const args = [
    '-y',
    '-i', TMP_VIDEO,
    '-i', music,
    '-i', openSfx,
    '-i', wipeSfx,
  ];
  for (let i = 0; i < popTimesMs.length; i++) {
    args.push('-i', pop);
  }

  const filterParts = [
    '[1:a]atrim=0:8.5,afade=t=in:st=0:d=0.25,afade=t=out:st=7.6:d=0.9,volume=-2.5dB[mus]',
    '[2:a]adelay=2200|2200,volume=-2dB[sopen]',
    '[3:a]adelay=4250|4250,volume=-3dB[whip]',
    '[3:a]adelay=8000|8000,volume=-2dB[wipe]',
  ];
  const mixInputs = ['[mus]', '[sopen]', '[whip]', '[wipe]'];
  popTimesMs.forEach((ms, idx) => {
    const inp = 4 + idx;
    filterParts.push(`[${inp}:a]adelay=${ms}|${ms},volume=-3dB[p${idx}]`);
    mixInputs.push(`[p${idx}]`);
  });

  filterParts.push(
    `${mixInputs.join('')}amix=inputs=${mixInputs.length}:duration=first:normalize=0,` +
      'alimiter=limit=0.84:level=disabled:attack=5:release=50[aout]'
  );

  args.push(
    '-filter_complex', filterParts.join(';'),
    '-map', '0:v',
    '-map', '[aout]',
    '-c:v', 'copy',
    '-c:a', 'aac',
    '-b:a', '192k',
    '-ar', '48000',
    '-movflags', '+faststart',
    FINAL_OUT
  );

  execFileSync('ffmpeg', args, { stdio: 'inherit' });
  console.log('Saved final scored Intro Video:', FINAL_OUT);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
