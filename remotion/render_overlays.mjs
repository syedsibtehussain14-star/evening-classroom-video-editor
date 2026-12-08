import path from 'node:path';
import fs from 'node:fs';
import { bundle } from '@remotion/bundler';
import {
  openBrowser,
  renderMedia,
  selectComposition,
} from '@remotion/renderer';

const OUT_DIR = path.resolve('..', '.cache', 'overlays');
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

const OVERLAY_JOBS = [
  {
    id: 'B01_opening',
    beat: 'B01',
    offsetSec: 1.0,
    sfx: 'pop',
    props: {
      variant: 'opening',
      tag: 'Crash Course Sociology · Urdu',
      title: 'CULTURES, SUBCULTURES & COUNTERCULTURES',
      subtitle: 'Norms · Symbols · Languages · Culture A vs Culture B',
      accentColor: '#38BDF8',
      position: 'bottom-center',
    },
  },
  {
    id: 'B02_rules',
    beat: 'B02',
    offsetSec: 2.0,
    sfx: 'pop',
    props: {
      variant: 'lower-third',
      tag: 'Culture Rules',
      title: 'Beyond Nationality & Language',
      subtitle: 'No fixed count of cultures — yet recognizable patterns',
      accentColor: '#38BDF8',
      position: 'bottom-left',
    },
  },
  {
    id: 'B03_cricket',
    beat: 'B03',
    offsetSec: 0.5,
    sfx: 'pop',
    props: {
      variant: 'split',
      tag: 'Cultural Contrasts',
      title: 'Everyday Choices',
      leftTitle: 'Cricket Match',
      leftSubtitle: 'Jeeto Pakistan · Anarkali',
      rightTitle: 'Art Gallery',
      rightSubtitle: 'Jo Bichar Gaye · Designer Brands',
      accentColor: '#E6483C',
      position: 'bottom-center',
    },
  },
  {
    id: 'B03_sponsor',
    beat: 'B03',
    offsetSec: 18.0,
    sfx: 'pop',
    props: {
      variant: 'lower-third',
      tag: 'Disclaimer',
      title: 'Not A Paid Promotion!',
      subtitle: 'Sana Safinaz & Republic — still waiting on that sponsorship',
      accentColor: '#E6483C',
      position: 'bottom-left',
    },
  },
  {
    id: 'B04_class',
    beat: 'B04',
    offsetSec: 2.5,
    sfx: 'pop',
    props: {
      variant: 'concept',
      tag: 'Key Concept',
      title: 'SOCIAL CLASS',
      subtitle: 'One of the key ways to tell cultural patterns apart',
      accentColor: '#E6483C',
      position: 'bottom-left',
    },
  },
  {
    id: 'B05_highlow',
    beat: 'B05',
    offsetSec: 6.0,
    sfx: 'pop',
    props: {
      variant: 'split',
      tag: 'Culture & Class',
      title: 'Class Shapes Culture',
      leftTitle: 'Popular / Low Culture',
      leftSubtitle: 'Behaviors & ideas followed by the majority',
      rightTitle: 'High Culture',
      rightSubtitle: 'Cultural patterns of society’s elite (not “better”)',
      accentColor: '#38BDF8',
      position: 'bottom-center',
    },
  },
  {
    id: 'B06_cinema',
    beat: 'B06',
    offsetSec: 5.0,
    sfx: 'pop',
    props: {
      variant: 'split',
      tag: 'Pakistani Media',
      title: 'Different Audiences, Same Society',
      leftTitle: 'The Legend of Maula Jatt',
      leftSubtitle: 'Massive Popular Blockbuster · Lux Style Awards',
      rightTitle: 'Joyland',
      rightSubtitle: 'Literary & Art Film Festivals · Critical Acclaim',
      accentColor: '#FACC15',
      position: 'bottom-center',
    },
  },
  {
    id: 'B07_subculture',
    beat: 'B07',
    offsetSec: 4.0,
    sfx: 'pop',
    props: {
      variant: 'concept',
      tag: 'Definition',
      title: 'SUBCULTURES',
      subtitle: 'Cultural patterns that set apart a segment of a society’s population',
      accentColor: '#38BDF8',
      position: 'bottom-left',
    },
  },
  {
    id: 'B07_burgers',
    beat: 'B07',
    offsetSec: 25.0,
    sfx: 'pop',
    props: {
      variant: 'pills',
      tag: 'Material Culture · Burgers',
      title: 'Subculture Markers',
      pills: ['Branded Gym Gear', 'Iced Latte', 'Netflix Subscription', 'Western Aesthetics'],
      accentColor: '#A3E635',
      position: 'bottom-left',
    },
  },
  {
    id: 'B08_norm',
    beat: 'B08',
    offsetSec: 8.5,
    sfx: 'pop',
    props: {
      variant: 'split',
      tag: 'Who Decides?',
      title: 'Power & Cultural Norms',
      leftTitle: 'High Power Groups',
      leftSubtitle: 'Define the Norm / Standard',
      rightTitle: 'Less Power Groups',
      rightSubtitle: 'Labeled as Subgroups',
      accentColor: '#38BDF8',
      position: 'bottom-center',
    },
  },
  {
    id: 'B09_meltingpot',
    beat: 'B09',
    offsetSec: 6.0,
    sfx: 'pop',
    props: {
      variant: 'pills',
      tag: 'Sociology Term',
      title: 'Pakistan: The Melting Pot?',
      pills: ['Punjabi', 'Pashto', 'Balochi', 'Saraiki', 'Urdu-Speaking'],
      accentColor: '#38BDF8',
      position: 'bottom-left',
    },
  },
  {
    id: 'B10_privileged',
    beat: 'B10',
    offsetSec: 8.0,
    sfx: 'pop',
    props: {
      variant: 'concept',
      tag: 'Critical Question',
      title: 'PRIVILEGED CULTURAL ROLE',
      subtitle: 'When one dominant flavor covers the rest, is it truly a melting pot?',
      accentColor: '#FACC15',
      position: 'bottom-left',
    },
  },
  {
    id: 'B11_ethno',
    beat: 'B11',
    offsetSec: 12.0,
    sfx: 'pop',
    props: {
      variant: 'concept',
      tag: 'Key Concept',
      title: 'ETHNOCENTRISM',
      subtitle: 'Judging another culture strictly by the standards of your own',
      accentColor: '#E6483C',
      position: 'bottom-left',
    },
  },
  {
    id: 'B12_centrism',
    beat: 'B12',
    offsetSec: 4.0,
    sfx: 'pop',
    props: {
      variant: 'split',
      tag: 'Historical Lens',
      title: 'Shifting Focus in Research',
      leftTitle: 'Eurocentrism',
      leftSubtitle: 'Prioritizing European standards in history',
      rightTitle: 'Afrocentrism',
      rightSubtitle: 'Centering African contributions & perspectives',
      accentColor: '#A3E635',
      position: 'bottom-center',
    },
  },
  {
    id: 'B13_multicult',
    beat: 'B13',
    offsetSec: 6.0,
    sfx: 'pop',
    props: {
      variant: 'concept',
      tag: 'Key Concept',
      title: 'MULTICULTURALISM',
      subtitle: 'Recognizing cultural diversity & equal standing (Cultural Relativism)',
      accentColor: '#38BDF8',
      position: 'bottom-left',
    },
  },
  {
    id: 'B14_theories',
    beat: 'B14',
    offsetSec: 10.0,
    sfx: 'pop',
    props: {
      variant: 'split',
      tag: 'Sociological Theories',
      title: 'How Do Cultures Fit Together?',
      leftTitle: 'Structural Functionalism',
      leftSubtitle: 'Culture creates cohesiveness & social order',
      rightTitle: 'Conflict Theory',
      rightSubtitle: 'Dominant cultures disenfranchise subgroups',
      accentColor: '#38BDF8',
      position: 'bottom-center',
    },
  },
  {
    id: 'B15_counter',
    beat: 'B15',
    offsetSec: 5.5,
    sfx: 'pop',
    props: {
      variant: 'concept',
      tag: 'Active Pushback',
      title: 'COUNTERCULTURES',
      subtitle: 'Pushing back on mainstream culture to change how society functions · e.g. Aurat March',
      accentColor: '#E6483C',
      position: 'bottom-left',
    },
  },
  {
    id: 'B16_lag',
    beat: 'B16',
    offsetSec: 9.0,
    sfx: 'pop',
    props: {
      variant: 'concept',
      tag: 'Cultural Dynamics',
      title: 'CULTURAL LAG',
      subtitle: 'Some parts of culture change faster than others · Agrarian summer break -> Urban schools',
      accentColor: '#FACC15',
      position: 'bottom-left',
    },
  },
  {
    id: 'B17_drivers12',
    beat: 'B17',
    offsetSec: 5.0,
    sfx: 'pop',
    props: {
      variant: 'pills',
      tag: 'How Culture Changes',
      title: '01 Inventions & 02 Discoveries',
      pills: ['Emojis & Smartphones', 'Democracy & Banking', 'Tomatoes -> Chicken Karahi!'],
      accentColor: '#38BDF8',
      position: 'bottom-left',
    },
  },
  {
    id: 'B18_diffusion',
    beat: 'B18',
    offsetSec: 6.0,
    sfx: 'pop',
    props: {
      variant: 'pills',
      tag: '03 Cultural Diffusion',
      title: 'Borrowed & Transformed',
      pills: ['Samosay · Central Asia / ME', 'Cricket · Britain', 'Chai · China', 'Laws · Adapted'],
      accentColor: '#A3E635',
      position: 'bottom-left',
    },
  },
  {
    id: 'B19_global',
    beat: 'B19',
    offsetSec: 7.0,
    sfx: 'pop',
    props: {
      variant: 'concept',
      tag: 'Globalization',
      title: 'SYMBOLIC INTERACTIONISM',
      subtitle: 'Shared reality across borders: American Burgers · Korean K-Pop · Overlapping Cultures',
      accentColor: '#38BDF8',
      position: 'bottom-left',
    },
  },
  {
    id: 'B20_verdict',
    beat: 'B20',
    offsetSec: 18.0,
    sfx: 'pop',
    props: {
      variant: 'lower-third',
      tag: 'Takeaway',
      title: 'The Fabric That Binds Society',
      subtitle: 'Both cooperation and conflict shape how culture holds us together',
      accentColor: '#FACC15',
      position: 'bottom-left',
    },
  },
  {
    id: 'B21_recap',
    beat: 'B21',
    offsetSec: 2.0,
    sfx: 'pop',
    props: {
      variant: 'pills',
      tag: 'Episode Recap',
      title: 'What We Covered Today',
      pills: ['High vs Low Culture', 'Subcultures', 'Ethnocentrism & Multiculturalism', 'Countercultures & Change'],
      accentColor: '#38BDF8',
      position: 'bottom-left',
    },
  },
];

async function main() {
  const t0 = Date.now();
  console.log('Bundling Remotion project...');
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
    // 1. DiagonalWipe (alpha ProRes 4444)
    const wipeComp = await selectComposition({
      serveUrl,
      id: 'DiagonalWipe',
      puppeteerInstance: browser,
    });
    const wipeOut = path.join(OUT_DIR, 'diagonal_wipe.mov');
    await renderMedia({
      composition: wipeComp,
      serveUrl,
      puppeteerInstance: browser,
      codec: 'prores',
      proResProfile: '4444',
      imageFormat: 'png',
      pixelFormat: 'yuva444p10le',
      chromiumOptions: gpuOpts,
      concurrency: 4,
      outputLocation: wipeOut,
      logLevel: 'error',
    });
    console.log('Rendered diagonal_wipe.mov');

    // 2. EndCard (skip if already rendered)
    const endOut = path.join(OUT_DIR, 'end_card.mp4');
    if (!fs.existsSync(endOut)) {
      const endComp = await selectComposition({
        serveUrl,
        id: 'EndCard',
        puppeteerInstance: browser,
      });
      await renderMedia({
        composition: endComp,
        serveUrl,
        puppeteerInstance: browser,
        codec: 'h264',
        chromiumOptions: gpuOpts,
        concurrency: 4,
        outputLocation: endOut,
        logLevel: 'error',
      });
      console.log('Rendered end_card.mp4');
    }

    // 3. All 23 OverlayCards (alpha ProRes 4444)
    for (const job of OVERLAY_JOBS) {
      const comp = await selectComposition({
        serveUrl,
        id: 'OverlayCard',
        inputProps: job.props,
        puppeteerInstance: browser,
      });
      const outPath = path.join(OUT_DIR, `${job.id}.mov`);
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
        inputProps: job.props,
        outputLocation: outPath,
        logLevel: 'error',
      });
      console.log(`Rendered ${job.id}.mov`);
    }

    fs.writeFileSync(
      path.join(OUT_DIR, 'overlay_schedule.json'),
      JSON.stringify(OVERLAY_JOBS, null, 2),
      'utf-8'
    );
    console.log(`ALL OVERLAYS RENDERED in ${((Date.now() - t0) / 1000).toFixed(1)}s`);
  } finally {
    await browser.close({ silent: false });
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
