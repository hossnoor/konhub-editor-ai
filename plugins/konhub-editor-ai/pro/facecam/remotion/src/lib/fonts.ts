// الافتراضي عربي: كل النصوص بخط Cairo (أو خط الـGuideline/الخطة).
// الخطوط الأصلية لـfacecammaxxing (Anton · Archivo Black · Inter · Instrument Serif · Space Mono · Parisienne) للاتيني بس لو انطلبت:
// HOSS_LATIN_FONTS=original أو plan.json ← "latinFonts": "original" (تحتاج نت) — والعربي يبقى Cairo.
import { loadFont as anton } from '@remotion/google-fonts/Anton';
import { loadFont as archivo } from '@remotion/google-fonts/ArchivoBlack';
import { loadFont as inter } from '@remotion/google-fonts/Inter';
import { loadFont as serif } from '@remotion/google-fonts/InstrumentSerif';
import { loadFont as mono } from '@remotion/google-fonts/SpaceMono';
import { loadFont as script } from '@remotion/google-fonts/Parisienne';
import { loadFont as loadLocal } from '@remotion/fonts';
import { staticFile } from 'remotion';
import { CHOICE, ORIGINAL } from './fontchoice.generated';

const g = !ORIGINAL ? null : {
  A: anton('normal', { weights: ['400'], subsets: ['latin'] }),
  B: archivo('normal', { weights: ['400'], subsets: ['latin'] }),
  I: inter('normal', { weights: ['500', '600', '700', '800'], subsets: ['latin'] }),
  S: serif('italic', { weights: ['400'], subsets: ['latin'] }),
  M: mono('normal', { weights: ['400', '700'], subsets: ['latin'] }),
  P: script('normal', { weights: ['400'], subsets: ['latin'] }),
};
const W: [string, string][] = [['300', 'cairo-300'], ['400', 'cairo-400'], ['500', 'cairo-500'], ['600', 'cairo-500'], ['700', 'cairo-700'], ['800', 'cairo-900'], ['900', 'cairo-900']];
const ar = W.map(([weight, f]) => loadLocal({ family: 'Cairo', url: staticFile(`fonts/${f}.ttf`), weight, format: 'truetype' }));
for (const f of CHOICE.files) ar.push(loadLocal({ family: CHOICE.family, url: staticFile(`fonts/${f.file}`), weight: f.weight, format: 'truetype' }));
ar.push(loadLocal({ family: 'CairoDisplay', url: staticFile('fonts/cairo-900.ttf'), weight: '100 900', format: 'truetype' }));   // بديل Anton/Archivo (عناوين ثقيلة)
const AR = (CHOICE.family ? `'${CHOICE.family}', ` : '') + "'Cairo', system-ui, sans-serif";
const ARD = (CHOICE.family ? `'${CHOICE.family}', ` : '') + "'CairoDisplay', 'Cairo', system-ui, sans-serif";
const st = (fam?: string, d = false) => (fam ? `${fam}, ${d ? ARD : AR}` : d ? ARD : AR);

export const FONT = {
  anton: st(g?.A.fontFamily, true), bold: st(g?.B.fontFamily, true), ui: st(g?.I.fontFamily),
  serif: st(g?.S.fontFamily), mono: st(g?.M.fontFamily), script: st(g?.P.fontFamily),
} as const;
export type FontKey = keyof typeof FONT;
export const fontsReady = Promise.all([...(g ? Object.values(g).map((f) => f.waitUntilDone()) : []), ...ar]);
