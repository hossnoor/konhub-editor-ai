# -*- coding: utf-8 -*-
"""find.py — بحث بكتالوج Hoss + مكتبة HyperFrames + مكتبة الأصوات
   python3 find.py <كلمة> [كلمة…]       ← الأقرب أول (عربي أو إنجليزي)
   python3 find.py --cat L              ← كل فئة (A X U S C Z L M H T F B V R E I P)
   python3 find.py --id M-02            ← تفاصيل أداة"""
import sys, os, json, re
D = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.join(os.path.dirname(D), "engine")
args = [a for a in sys.argv[1:] if a != "-"]
cat = json.load(open(os.path.join(D, "catalog.json"), encoding="utf-8"))
norm = lambda t: re.sub(r"[ًٌٍَُِّْـ]", "", (t or "").lower()).replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ة", "ه").replace("ى", "ي")
def show(e, full=False):
    print(f"[{e['id']}] {e['name']}  ({e['engine']})")
    print(f"     متى: {e['when']}" + (f"  ⛔ {e['avoid']}" if e.get("avoid") else ""))
    print(f"     كيف: {e['how']}")
    if full: print(f"     وش تسوي: {e['what']}\n     وسوم: {e['tags']}")
if not args: print(__doc__); [print(f"  {c['id']}  {c['name']} — {c['desc']}") for c in cat["categories"]]; sys.exit()
if args[0] == "--cat":
    c = args[1].upper(); [show(e) for e in cat["items"] if e["cat"] == c]; sys.exit()
if args[0] == "--id":
    [show(e, True) for e in cat["items"] if e["id"].lower() == args[1].lower()]; sys.exit()
SYN = {"عداد": "count counter number", "رقم": "number stat count", "ارقام": "number stat", "رسم بياني": "chart graph", "بياني": "chart graph", "اعمده": "bar chart", "خط": "line",
       "انتقال": "transition", "خريطه": "map", "اشعار": "notification", "محادثه": "chat message", "شعار": "logo", "كابشن": "caption subtitle", "اسم": "lower third name",
       "نسبه": "percent progress ring", "مقارنه": "comparison versus", "قائمه": "list", "خطوات": "steps stepper", "مؤشر": "cursor", "كتابه": "kinetic text type",
       "عنوان": "title headline", "صوره": "image photo", "جوال": "phone device", "تطبيق": "app ui", "تقييم": "rating star", "سعر": "price", "تايمر": "timer countdown",
       "ووش": "whoosh", "بوب": "pop", "ضربه": "impact hit", "كليك": "click", "جرس": "ding", "رايزر": "riser", "كيبورد": "typing", "قلتش": "glitch", "تاكيد": "confirmation success"}
Q = [norm(a) for a in args]
Q += [w for q in list(Q) for k, v in SYN.items() if norm(k) == q or norm(k) in q for w in v.split()]
def score(text): t = norm(text); return sum(3 if re.search(r"(^|\s)" + re.escape(q) + r"(\s|$)", t) else (1 if q in t else 0) for q in Q)
hits = sorted(((score(" ".join([e["id"], e["name"], e["what"], e["when"], e["tags"], e["how"]])), e) for e in cat["items"]), key=lambda x: -x[0])
hits = [e for s, e in hits if s > 0][:12]
print(f"🧰 الكتالوج ({len(hits)}):") if hits else print("🧰 الكتالوج: ولا شي")
for e in hits: show(e)
# مكتبة HyperFrames
idx = os.path.join(ENG, "html", "registry", "INDEX.md")
if os.path.exists(idx):
    rows = [l for l in open(idx, encoding="utf-8") if l.startswith("| `")]
    hh = sorted(((score(l), l) for l in rows), key=lambda x: -x[0]); hh = [l for s, l in hh if s > 0][:10]
    if hh:
        print(f"\n🎞️ HyperFrames ({len(hh)}) — الملف engine/html/registry/<القطعة>/:")
        for l in hh:
            c = [x.strip() for x in l.strip().strip("|").split("|")]; print(f"  {c[0]}  {c[1]} — {c[2][:110]}" + (f"  [{c[6]}]" if len(c) > 6 and c[6] else ""))
# الأصوات
man = os.path.join(ENG, "sfx", "manifest.json")
if os.path.exists(man):
    m = json.load(open(man, encoding="utf-8")); items = m.get("bundled", [])
    ss = sorted(((score(" ".join(str(i.get(k, "")) for k in ("category", "file", "name", "description", "tags"))), i) for i in items), key=lambda x: -x[0])
    ss = [i for s, i in ss if s > 0][:8]
    if ss:
        print(f"\n🔊 أصوات ({len(ss)}) — sfx.json ← \"file\": [[ث, \"<الملف>\", 0.1]]:")
        for i in ss: print(f"  {i.get('file') if '/' in str(i.get('file')) else str(i.get('category'))+'/'+str(i.get('file'))}  {(i.get('description') or i.get('name') or '')[:80]}")
