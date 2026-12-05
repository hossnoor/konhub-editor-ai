/* Konhub Editor AI V1.7 — وضع الشاشة المقسومة (شير سكرين فوق · الشخص تحت)
   يشتغل بس لو reel.json ← layout:"split" (يحطه أمر `split`). قواعد المستخدم الثابتة لهالنوع:
   • عادي: الفيديو كما هو (بلا زوم) + الكابشن سطر واحد مركزه على الحد بين الشاشة والشخص
   • وقت الموشن: الشخص يختفي، الشاشة تنزل بكرت للنص السفلي، والرسم بالنص العلوي (topIn)
   • الكابشن يختفي وقت الموشن (الرسم يحمل الكلمة) */
(function(){
const R=window.REEL||{}; if(R.layout!=='split') return;
const SP=Object.assign({seam:0.5, screen:'top'},R.split||{});
const SEAMY=Math.round(SP.seam*1920);                 // الحد بالناتج
window.SPLIT={seam:SP.seam, seamY:SEAMY};
function mk(t){ for(const [s,e] of (window.MOT||[])){ if(t>=s-0.01&&t<=e+0.5) return eio(pr(t,s,s+0.5))*(1-eio(pr(t,e,e+0.5))); } return 0; }
window.splitK=mk;
/* الكابشن: كرت سطر واحد مركزه على الحد (card: الكرت ينتهي عند R.y-60 وطوله 139) */
window.vtarget=function(t){ return {x:0,y:SEAMY+130,w:1080,h:1920-SEAMY-130,r:0}; };
const _base=window.drawVideo;
window.drawVideo=function(t){
  const k=mk(t); if(k<=0.001){ _base(t); return; }
  const sw=VF.naturalWidth||1080, shh=VF.naturalHeight||1920, cut=shh*SP.seam;
  // أجزاء المصدر: الشاشة والشخص
  const scr = SP.screen==='top' ? {sy:0,sh:cut,dy0:0,dh0:SEAMY} : {sy:cut,sh:shh-cut,dy0:SEAMY,dh0:1920-SEAMY};
  const per = SP.screen==='top' ? {sy:cut,sh:shh-cut,dy:SEAMY,dh:1920-SEAMY} : {sy:0,sh:cut,dy:0,dh:SEAMY};
  // كرت الشاشة بالنص السفلي بنفس نسبة المصدر
  /* V1.7: داخل المنطقة الآمنة — x 200–880، وأسفله ≤ 1480 (تحته اسم الحساب وأزرار المنصات) */
  const cw=680, ch=Math.min(560, cw*scr.sh/sw), cx=200, cy=1480-ch;
  window.SPLIT.card={x:cx,y:cy,w:cw,h:ch};
  X.save(); X.fillStyle=BG; X.fillRect(0,0,W,H); X.restore();
  X.save(); X.globalAlpha=k; if(typeof grid==='function') grid(); X.restore();
  X.save(); X.globalAlpha=1-k; X.drawImage(VF,0,per.sy,sw,per.sh,0,per.dy,1080,per.dh); X.restore();   // الشخص يختفي بمكانه
  const dx=lerp(0,cx,k), dy=lerp(scr.dy0,cy,k), dw=lerp(1080,cw,k), dh=lerp(scr.dh0,ch,k), r=34*k;
  X.save(); X.shadowColor='rgba(0,0,0,'+(0.5*k)+')'; X.shadowBlur=50*k; X.shadowOffsetY=18*k; X.fillStyle='#000'; rr(dx,dy,dw,dh,r); X.fill(); X.restore();
  X.save(); rr(dx,dy,dw,dh,r); X.clip(); X.drawImage(VF,0,scr.sy,sw,scr.sh,dx,dy,dw,dh); X.restore();
  X.save(); X.strokeStyle=cINK(0.16*k); X.lineWidth=3; rr(dx,dy,dw,dh,r); X.stroke(); X.restore();
};
/* لوحة الرسم بالنص العلوي — إحداثيات الشاشة مباشرة: x 80–1000 · y 300–840 (فوق 300 أزرار المنصات · تحت 840 عمود الأزرار يمين وكرت الشاشة) */
window.TOP={x0:80,x1:1000,y0:300,y1:840};
window.topIn=function(t,s,e,fn){ if(t<s+0.35||t>e) return; const k=ease(pr(t,s+0.35,s+0.75)), o=1-pr(t,e-0.2,e);
  X.save(); X.globalAlpha*=k*o; X.translate(0,(1-k)*24); fn(t); X.restore(); };
})();
