// الخطوط الأصلية لـfacecammaxxing (Anton · Archivo Black · Inter · Instrument Serif · Space Mono · Parisienne) كما هي،
// + تكيّف عربي فقط: كل عائلة لها احتياطي عربي (KonhubBase أو خط الـGuideline) للحروف العربية.
// بدون نت (HOSS_OFFLINE_FONTS=1): الخطوط الأصلية ما تنحمّل والعربي/الاحتياطي يغطي.
import { loadFont as anton } from '@remotion/google-fonts/Anton';
import { loadFont as archivo } from '@remotion/google-fonts/ArchivoBlack';
import { loadFont as inter } from '@remotion/google-fonts/Inter';
import { loadFont as serif } from '@remotion/google-fonts/InstrumentSerif';
import { loadFont as mono } from '@remotion/google-fonts/SpaceMono';
import { loadFont as script } from '@remotion/google-fonts/Parisienne';
import { loadFont as loadLocal } from '@remotion/fonts';
import { staticFile } from 'remotion';
import { CHOICE, OFFLINE } from './fontchoice.generated';

const g = OFFLINE ? null : {
  A: anton('normal', { weights: ['400'], subsets: ['latin'] }),
  B: archivo('normal', { weights: ['400'], subsets: ['latin'] }),
  I: inter('normal', { weights: ['500', '600', '700', '800'], subsets: ['latin'] }),
  S: serif('italic', { weights: ['400'], subsets: ['latin'] }),
  M: mono('normal', { weights: ['400', '700'], subsets: ['latin'] }),
  P: script('normal', { weights: ['400'], subsets: ['latin'] }),
};
const W: [string, string][] = [['300', 'base-300'], ['400', 'base-400'], ['500', 'base-500'], ['600', 'base-500'], ['700', 'base-700'], ['800', 'base-900'], ['900', 'base-900']];
const ar = W.map(([weight, f]) => loadLocal({ family: 'KonhubBase', url: staticFile(`fonts/${f}.ttf`), weight, format: 'truetype' }));
for (const f of CHOICE.files) ar.push(loadLocal({ family: CHOICE.family, url: staticFile(`fonts/${f.file}`), weight: f.weight, format: 'truetype' }));
const AR = (CHOICE.family ? `'${CHOICE.family}', ` : '') + "'KonhubBase', system-ui, sans-serif";
const st = (fam?: string) => (fam ? `${fam}, ${AR}` : AR);

export const FONT = {
  anton: st(g?.A.fontFamily), bold: st(g?.B.fontFamily), ui: st(g?.I.fontFamily),
  serif: st(g?.S.fontFamily), mono: st(g?.M.fontFamily), script: st(g?.P.fontFamily),
} as const;
export type FontKey = keyof typeof FONT;
export const fontsReady = Promise.all([...(g ? Object.values(g).map((f) => f.waitUntilDone()) : []), ...ar]);
