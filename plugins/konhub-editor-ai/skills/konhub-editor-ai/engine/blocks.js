/* Konhub Editor AI — قطع بناء للموشن (مو مشاهد جاهزة).
   كل قطعة تتكفّل بالتفاصيل التقنية (دخول ناعم على توقيت الكلمة، نص عربي يتقاس ويصغر لين يدخل، ألوان الفيديو،
   ظل وزوايا) — وشكل المشهد نفسه وفكرته تنبني من معنى الكلام بكل فيديو.
   الإحداثيات بنظام panelIn: x 130–950 · y 278–458 (يتكبّر 1.2 ويرتفع للثلث العلوي تلقائياً).
   التوقيت: s = لحظة الكلمة (W_(جملة,كلمة)). كل قطعة ترجع ولا تحتاج save/restore منك. */
(function(){
const B={};
const k_=(t,s,d)=>ease(pr(t,s,s+(d||0.3)));
/* حركة دخول موحّدة: fade + رفعة بسيطة + تكبير من 0.95 (بلا ارتداد) */
B.enter=function(t,s,fn,o){ o=o||{}; const k=k_(t,s,o.dur); if(k<=0) return 0;
  X.save(); X.globalAlpha*=k; const cx=o.cx||540, cy=o.cy||368, sc=0.95+0.05*k;
  X.translate(cx,cy+(1-k)*(o.rise==null?14:o.rise)); X.scale(sc,sc); X.translate(-cx,-cy); fn(k); X.restore(); return k; };
/* نص عربي يصغر لين يدخل بعرض maxW */
B.text=function(t,s,txt,x,y,o){ o=o||{}; let fs=o.size||56; const wt=o.weight||800, al=o.align||'right';
  X.save(); X.font=F_(wt,fs); while(X.measureText(txt).width>(o.maxW||800)&&fs>26){fs-=2;X.font=F_(wt,fs);} X.restore();
  return B.enter(t,s,()=>T(txt,x,y,F_(wt,fs),o.color||INK,al,'rtl'),{cx:x,cy:y,dur:o.dur}); };
/* بطاقة (لوحة) بظل وزوايا، ومحتوى اختياري */
B.card=function(t,s,x,y,w,h,o,inner){ o=o||{};
  return B.enter(t,s,(k)=>{ X.save(); X.shadowColor='rgba(0,0,0,0.35)'; X.shadowBlur=24; X.shadowOffsetY=8;
    X.fillStyle=o.fill||cINK(0.09); rr(x,y,w,h,o.r==null?18:o.r); X.fill(); X.restore();
    if(o.stroke){ X.save(); X.strokeStyle=o.stroke; X.lineWidth=3; rr(x,y,w,h,o.r==null?18:o.r); X.stroke(); X.restore(); }
    if(inner) inner(k); },{cx:x+w/2,cy:y+h/2,dur:o.dur}); };
/* رقم يعدّ لين يوقف على القيمة عند لحظة نطقها (s = بداية العد، e = لحظة الرقم) */
B.counter=function(t,s,e,val,x,y,o){ o=o||{}; if(t<s) return; const k=eio(pr(t,s,e)); const v=Math.round(val*k);
  const txt=(o.prefix||'')+v.toLocaleString('en-US')+(o.suffix||'');
  X.save(); X.globalAlpha*=Math.min(1,(t-s)/0.2); T(txt,x,y,F_(o.weight||900,o.size||90),o.color||ACC,o.align||'center','ltr'); X.restore(); };
/* شريط يمتلي (نسبة/مقارنة) — من اليمين لليسار (عربي) */
B.bar=function(t,s,x,y,w,h,frac,o){ o=o||{}; const k=k_(t,s,0.25); if(k<=0) return;
  X.save(); X.globalAlpha*=k; X.fillStyle=o.track||cINK(0.09); rr(x,y,w,h,h/2); X.fill();
  const f=eio(pr(t,s+0.1,s+(o.dur||0.7)))*frac, fw=Math.max(h,w*f); X.fillStyle=o.color||ACC; rr(x+w-fw,y,fw,h,h/2); X.fill(); X.restore(); };
/* سهم يرتسم من نقطة لنقطة */
B.arrow=function(t,s,x1,y1,x2,y2,o){ o=o||{}; const k=eio(pr(t,s,s+(o.dur||0.4))); if(k<=0) return;
  const x=lerp(x1,x2,k), y=lerp(y1,y2,k), a=Math.atan2(y2-y1,x2-x1);
  X.save(); X.strokeStyle=o.color||cINK(0.5); X.lineWidth=o.width||5; X.lineCap='round'; X.beginPath(); X.moveTo(x1,y1); X.lineTo(x,y); X.stroke();
  if(k>0.85){ X.beginPath(); X.moveTo(x,y); X.lineTo(x-16*Math.cos(a-0.5),y-16*Math.sin(a-0.5)); X.moveTo(x,y); X.lineTo(x-16*Math.cos(a+0.5),y-16*Math.sin(a+0.5)); X.stroke(); }
  X.restore(); };
/* شارة رقم/رمز دائرية */
B.badge=function(t,s,txt,cx,cy,o){ o=o||{}; const r=o.r||52;
  return B.enter(t,s,()=>{ X.fillStyle=o.fill||ACC; X.beginPath(); X.arc(cx,cy,r,0,7); X.fill(); T(String(txt),cx,cy+4,F_(900,r*1.2),o.ink||onACC()); },{cx,cy}); };
/* حبّة نص (pill) */
B.pill=function(t,s,txt,cx,cy,o){ o=o||{}; return B.enter(t,s,(k)=>pill(txt,cx,cy,o.size||34,o.fill===undefined?ACC:o.fill,o.ink||onACC(),1),{cx,cy}); };
/* خط يرتسم (فاصل/تسطير) */
B.line=function(t,s,x1,y,x2,o){ o=o||{}; const k=eio(pr(t,s,s+(o.dur||0.35))); if(k<=0) return;
  X.save(); X.strokeStyle=o.color||ACC; X.lineWidth=o.width||5; X.lineCap='round'; X.beginPath(); X.moveTo(x2,y); X.lineTo(lerp(x2,x1,k),y); X.stroke(); X.restore(); };
/* علامة ✓ أو ✕ تنرسم */
B.mark=function(t,s,kind,cx,cy,o){ o=o||{}; const k=eio(pr(t,s,s+0.3)); if(k<=0) return; const z=o.size||28;
  X.save(); X.strokeStyle=o.color||(kind==='x'?CLAY:ACC); X.lineWidth=o.width||8; X.lineCap='round'; X.lineJoin='round'; X.beginPath();
  if(kind==='x'){ X.moveTo(cx-z,cy-z); X.lineTo(cx-z+2*z*Math.min(1,k*2),cy-z+2*z*Math.min(1,k*2)); if(k>0.5){ const q=(k-0.5)*2; X.moveTo(cx+z,cy-z); X.lineTo(cx+z-2*z*q,cy-z+2*z*q); } }
  else { X.moveTo(cx-z,cy); const q=Math.min(1,k*2); X.lineTo(cx-z+z*0.8*q,cy+z*0.7*q); if(k>0.5){ const q2=(k-0.5)*2; X.lineTo(cx-z*0.2+z*1.2*q2,cy+z*0.7-z*1.5*q2); } }
  X.stroke(); X.restore(); };
/* أيقونات outline بخط عريض (دليل الهوية V1.10 — أنيقة أكثر من الملوّنة المعبّاة) — اسم: box · store · person · money · clock · up · down · megaphone · chart · lock */
B.icon=function(t,s,name,cx,cy,o){ o=o||{}; const z=o.size||40, c=o.color||ACC;
  return B.enter(t,s,()=>{ X.save(); X.translate(cx,cy); X.strokeStyle=c; X.fillStyle=c; X.lineWidth=Math.max(4,z*0.15);   /* V1.10 دليل الهوية: أيقونات outline بخط أعرض شوي للوضوح — بدون تعبئة */ X.lineCap='round'; X.lineJoin='round'; X.beginPath();
    switch(name){
      case 'box': rr(-z,-z*0.6,2*z,1.4*z,6); X.stroke(); X.beginPath(); X.moveTo(-z,-z*0.2); X.lineTo(z,-z*0.2); X.stroke(); break;
      case 'store': rr(-z*1.1,-z*0.9,2.2*z,z*0.5,6); X.stroke(); X.beginPath(); rr(-z,-z*0.4,2*z,1.3*z,6); X.stroke(); X.beginPath(); rr(-z*0.3,z*0.35,z*0.6,z*0.55,4); X.stroke(); break;
      case 'person': X.arc(0,-z*0.42,z*0.38,0,7); X.stroke(); X.beginPath(); X.moveTo(-z*0.8,z*0.9); X.quadraticCurveTo(-z*0.8,z*0.1,0,z*0.1); X.quadraticCurveTo(z*0.8,z*0.1,z*0.8,z*0.9); X.closePath(); X.stroke(); break;
      case 'money': X.arc(0,0,z*0.9,0,7); X.stroke(); T('$',0,2,F_(900,z*1.1),c); break;
      case 'clock': X.arc(0,0,z*0.9,0,7); X.stroke(); X.beginPath(); X.moveTo(0,0); X.lineTo(0,-z*0.55); X.moveTo(0,0); X.lineTo(z*0.4,z*0.2); X.stroke(); break;
      case 'up': X.moveTo(0,z); X.lineTo(0,-z); X.moveTo(-z*0.6,-z*0.4); X.lineTo(0,-z); X.lineTo(z*0.6,-z*0.4); X.stroke(); break;
      case 'down': X.moveTo(0,-z); X.lineTo(0,z); X.moveTo(-z*0.6,z*0.4); X.lineTo(0,z); X.lineTo(z*0.6,z*0.4); X.stroke(); break;
      case 'megaphone': X.moveTo(z*0.6,-z*0.45); X.lineTo(-z*0.7,-z*0.9); X.lineTo(-z*0.7,z*0.9); X.lineTo(z*0.6,z*0.45); X.closePath(); X.stroke(); X.beginPath(); rr(z*0.6,-z*0.45,z*0.4,z*0.9,4); X.stroke(); break;
      case 'chart': X.moveTo(-z,z); X.lineTo(-z*0.3,0); X.lineTo(z*0.2,z*0.4); X.lineTo(z,-z*0.8); X.stroke(); break;
      case 'lock': rr(-z*0.8,-z*0.1,1.6*z,1.1*z,8); X.stroke(); X.beginPath(); X.arc(0,-z*0.1,z*0.5,Math.PI,0); X.stroke(); X.beginPath(); X.arc(0,z*0.4,z*0.12,0,7); X.fill(); break;
    } X.restore(); },{cx,cy}); };
/* توزيع عناصر بتتابع (stagger) على توقيتات كلمات أو بفارق ثابت */
B.stagger=(s,i,gap)=>s+i*(gap||0.08);
window.B=B;
})();
