import path from 'node:path';
import fs from 'node:fs';
import { bundle } from '@remotion/bundler';
import {
  openBrowser,
  renderMedia,
  selectComposition,
} from '@remotion/renderer';

const OUT_DIR = path.resolve('..', 'Raw photages', 'vector animatons');
fs.mkdirSync(OUT_DIR, { recursive: true });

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

const FULL_SLIDES = [
  { id: 'EveningClassroomIntro', file: 'V01_EveningClassroomIntro.mp4' },
  { id: 'VectorCultureAB', file: 'V02_CultureA_vs_B.mp4' },
  { id: 'VectorHighVsLowCulture', file: 'V03_HighVsLowCulture_Slide.mp4' },
  { id: 'VectorSubcultureIcons', file: 'V04_Subculture_Burger_Icons.mp4' },
  { id: 'VectorSocietyGrid', file: 'V05_Society_Isometric_Grid.mp4' },
  { id: 'VectorKineticQuote', file: 'V06_Kinetic_Quote_Thesis.mp4' },
  { id: 'VectorDiffusionFlow', file: 'V07_Cultural_Diffusion_Flow.mp4' },
  { id: 'VectorEveningOutro', file: 'V08_EveningClassroom_Outro.mp4' },
];

const ALPHA_BADGES = [
  {
    compId: 'KineticWordPopup',
    file: 'V09_Popup_WorldOfCultures.mov',
    props: { text: 'WORLD OF CULTURES', color: '#A3E635' },
  },
  {
    compId: 'KineticWordPopup',
    file: 'V10_Popup_Ethnocentrism.mov',
    props: { text: 'ETHNOCENTRISM', color: '#FACC15' },
  },
  {
    compId: 'KineticWordPopup',
    file: 'V11_Popup_Multiculturalism.mov',
    props: { text: 'MULTICULTURALISM', color: '#38BDF8' },
  },
  {
    compId: 'CornerVectorBadge',
    file: 'V12_Badge_SocialClass.mov',
    props: { emoji: '🏛️', label: 'SOCIAL CLASS', accentColor: '#FF6B00' },
  },
  {
    compId: 'CornerVectorBadge',
    file: 'V13_Badge_Counterculture.mov',
    props: { emoji: '✊', label: 'COUNTERCULTURE', accentColor: '#E6483C' },
  },
  {
    compId: 'CornerVectorBadge',
    file: 'V14_Badge_CulturalLag.mov',
    props: { emoji: '⏳', label: 'CULTURAL LAG', accentColor: '#FACC15' },
  },
];

async function main() {
  const t0 = Date.now();
  console.log('Bundling Evening Classroom vector suite...');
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
    for (const s of FULL_SLIDES) {
      const comp = await selectComposition({
        serveUrl,
        id: s.id,
        puppeteerInstance: browser,
      });
      await renderMedia({
        composition: comp,
        serveUrl,
        puppeteerInstance: browser,
        codec: 'h264',
        chromiumOptions: gpuOpts,
        concurrency: 4,
        outputLocation: path.join(OUT_DIR, s.file),
        logLevel: 'error',
      });
      console.log('Rendered vector slide:', s.file);
    }

    for (const b of ALPHA_BADGES) {
      const comp = await selectComposition({
        serveUrl,
        id: b.compId,
        inputProps: b.props,
        puppeteerInstance: browser,
      });
      await renderMedia({
        composition: comp,
        serveUrl,
        puppeteerInstance: browser,
        codec: 'prores',
        proResProfile: '4444',
        imageFormat: 'png',
        pixelFormat: 'yuva444p10le',
        chromiumOptions: gpuOpts,
        concurrency: 4,
        inputProps: b.props,
        outputLocation: path.join(OUT_DIR, b.file),
        logLevel: 'error',
      });
      console.log('Rendered alpha vector badge:', b.file);
    }

    console.log(`ALL 14 VECTOR ANIMATIONS RENDERED in ${((Date.now() - t0) / 1000).toFixed(1)}s`);
  } finally {
    await browser.close({ silent: false });
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
