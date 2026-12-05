// Hoss: كل الخطوط محلية (بلا نت). ثمانية افتراضي؛ والخطة تقدر تختار أي خط من مكتبة Hoss (plan.json ← "font": "Cairo")
// render.mjs يكتب fontchoice.generated.ts قبل التجميع وينسخ ملفات الخط لمجلد الشغل.
import { loadFont } from '@remotion/fonts';
import { staticFile } from 'remotion';
import { CHOICE } from './fontchoice.generated';

const W: [string, string][] = [['300', 'base-300'], ['400', 'base-400'], ['500', 'base-500'], ['600', 'base-500'], ['700', 'base-700'], ['800', 'base-700'], ['900', 'base-900']];
const loads = W.map(([weight, f]) => loadFont({ family: 'KonhubBase', url: staticFile(`fonts/${f}.ttf`), weight, format: 'truetype' }));
for (const f of CHOICE.files) loads.push(loadFont({ family: CHOICE.family, url: staticFile(`fonts/${f.file}`), weight: f.weight, format: 'truetype' }));
const TH = "'KonhubBase', system-ui, sans-serif";
const CH = CHOICE.family ? `'${CHOICE.family}', ${TH}` : TH;
export const FONT = { anton: CH, bold: CH, ui: CH, serif: CH, mono: TH, script: CH } as const;
export type FontKey = keyof typeof FONT;
export const fontsReady = Promise.all(loads);
