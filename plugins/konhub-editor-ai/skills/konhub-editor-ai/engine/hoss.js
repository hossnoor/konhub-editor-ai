/* Konhub Editor AI V1.7 — طبقة الأسلوب فوق محرّك majed-video (MIT)
   يقرأ window.REEL (من reel.js الذي يبنيه scripts/reel.py من reel.json) ويطبّق:
   • تخطيط الموشن: الرسم بالثلث العلوي، والشخص بكرت مقصوص من فوق وتحت (CROPTOP من reel.py layout) بزوايا مدوّرة بالنص السفلي
   • تثبيت مكان الكابشن والشريط وقت الموشن (لكل ستايلات الكابشن)
   • ستايل الكابشن وعدد الأسطر من REEL.caption
   • الكفر داخل أول جزء من الثانية · بلا كرت ختام
   • أدوات مساعدة للمشاهد: W_ F_ pill badge_ ap_
   ⛔ V1.7 — المساحات المحظورة (انستقرام · تيك توك · فيسبوك · X) — كل شي مرسوم يبقى داخل:
     y 300–1480 · x 60–1020 فوق y=840 · x 200–880 من y=840 لين 1480 (عمود الأزرار يمين يبدأ ≈ y 870) */
(function(){
const R=window.REEL||{};
const CAP=Object.assign({style:null,maxLines:2,anchor:700},R.caption||{});
if(R.white) WHITE=R.white;
if(CAP.maxLines) MAXLINES=CAP.maxLines;
/* ═══ V4: التخطيط ديناميكي لكل نافذة موشن — المخرج يختار حسب اللقطة والمعنى (director/DIRECTOR.md) ═══
   reel.json ← motion: [[s,e,"layout"], ...]  أو  [{s,e,layout}] — بدون layout = card (السلوك القديم)
     card    الرسم فوق والشخص بكرت مقصوص تحته (اللوحة y 300–676)
     headout الشخص بكرت تحت وراسه طالع فوق حافة الكرت (يحتاج 13_matte.py) — عمق بدل كرت مسطّح
     cutout  الشخص مقصوص من الخلفية، واقف تحت قدّام الرسم (يحتاج 13_matte.py)
     full    الرسم ياخذ الشاشة كاملة والشخص يختفي (شرح كامل)
     lower   كرت صغير للشخص تحت والرسم ياخذ أغلب الشاشة
     behind  الشخص بملء الشاشة والكلمة الكبيرة ورا راسه (يحتاج 13_matte.py) */
const ML=(R.motion||[]).map(m=>Array.isArray(m)?{s:+m[0],e:+m[1],lay:m[2]||'card'}:{s:+m.s,e:+m.e,lay:m.layout||'card'});
window.MOT=ML.map(m=>[m.s,m.e]); window.MOTL=ML;
const R_HEAD={x:200,y:900,w:680,h:580,r:40};        /* راس برّا الكرت: الكرت داخل المنطقة الآمنة، والراس يطلع فوق 900 */
const R_LOW2={x:330,y:1080,w:420,h:400,r:36};       /* كرت صغير تحت: داخل x 200–880 و y ≤ 1480 */
const LAYR={card:R_DOWN,headout:R_HEAD,cutout:R_FULL,full:R_FULL,lower:R_LOW2,behind:R_FULL};   /* full/cutout: الفيديو يتلاشى بمكانه (fullK) بدل ما ينزلق — ما يمرّ بأسفل الشاشة */
/* مساحة الرسم الحرة لكل تخطيط (إحداثيات الشاشة) — للمشاهد: AREA_(t) · ولطبقة HTML: box:"area" */
const AREA={card:[105,300,870,376],headout:[105,300,870,330],cutout:[60,300,960,560],full:[60,300,960,1180],lower:[60,300,960,740],behind:null};
window.LAYOUT_=t=>{ const m=ML.find(w=>t>=w.s-0.05&&t<=w.e+0.05); return m?m.lay:null; };
window.AREA_=t=>{ const m=ML.find(w=>t>=w.s-0.05&&t<=w.e+0.05); const a=m&&AREA[m.lay]; return a?{x:a[0],y:a[1],w:a[2],h:a[3]}:null; };
/* الوجه بكل فريم (من 13_matte.py) — للمؤثرات اللي تتبع الوجه: {x,y,w,h} بإحداثيات الشاشة، أو null */
window.FACE_=t=>{ try{ const f=BEHIND&&BEHIND.faces&&BEHIND.faces[String(Math.round(t*30)+1)]; return f||null; }catch(e){ return null; } };

/* المشاهد: ملء الشاشة بين النوافذ، ومستطيل كل تخطيط داخلها */
const sc=[]; let last=0;
for(const m of ML){ if(m.s>last) sc.push({s:last,e:m.s,m:R_FULL}); sc.push(Object.assign({s:m.s,e:m.e,m:LAYR[m.lay]||R_DOWN}, m.lay==='card'?{gb:390}:{})); last=m.e; }
sc.push({s:last,e:9999,m:R_FULL}); SCENES=sc;

/* V4: أول وآخر نافذة «قدّام اللوحة»: الغرفة الأصلية تتلاشى ورا الشخص (وتتبلّر شوي) بدل ما تختفي فجأة */
window.cutRoom=function(t){ const c=(BEHIND&&BEHIND.cutouts||[]).find(c=>t>=c[0]&&t<=c[1]); if(!c) return;
  const a=1-Math.min(eio(pr(t,c[0],c[0]+0.45)),eio(1-pr(t,c[1]-0.4,c[1]))); if(a<=0.01) return;
  X.save(); X.globalAlpha*=a; X.filter='blur('+((1-a)*14).toFixed(1)+'px)'; X.drawImage(VF,0,0,W,H); X.restore(); };

/* لوحة حرة لأي تخطيط (غير card): تدخل وتطلع مع النافذة بدون تكبير — fn يرسم بإحداثيات الشاشة داخل AREA_(t) */
window.stage_=function(t,s,e,fn){ if(t<s||t>e) return; const k=ease(pr(t,s+0.12,s+0.5)), o=1-pr(t,e-0.22,e); if(k*o<=0) return;
  X.save(); X.globalAlpha*=k*o; X.translate(0,(1-k)*18); fn(t); X.restore(); };

/* الكابشن/الشريط وقت الموشن: مستطيل وهمي بأعلى عند anchor ← الكرت ينتهي عند anchor-60 والشريط عند anchor-30 */
const inMot=t=>MOT.some(m=>t>=m[0]&&t<m[1]);
const _vt=window.vtarget;
window.vtarget=function(t){ if(inMot(t)) return {x:0,y:CAP.anchor,w:1080,h:1920-CAP.anchor,r:0}; return _vt(t); };

/* اللوحة فوق الكرت داخل المنطقة الآمنة: إحداثيات المشهد (x 130–950 · y 265–620) ← الشاشة (x 105–975 · y 300–676)
   كانت 1.2 حول 288 فتطلع لـy≈160 تحت أزرار المنصات العلوية (بحث تيك توك · كاميرا انستقرام · نقاط X) */
const PNL={y0:265,ty:300,sc:1.06};
window.panelIn=function(t,s,e,fn){ if(t<s+TR-0.1||t>e)return; const k=ease(pr(t,s+TR-0.1,s+TR+0.25)), out=1-pr(t,e-0.2,e);
  X.save();X.globalAlpha*=k*out;X.translate(540,PNL.ty+(1-k)*22);X.scale(PNL.sc,PNL.sc);X.translate(-540,-PNL.y0);fn(t);X.restore();};

/* رسم الفيديو وقت الموشن: قص ثابت من فوق وتحت (من أعلى نقطة للرأس بالمشهد) داخل كرت بزوايا مدوّرة بالنص السفلي */
/* V1.7: الكرت داخل المنطقة الآمنة — تحته اسم الحساب والوصف، ويمينه عمود اللايك والتعليق (x>890 من y≈840) */
const CARD={x:200,y:700,w:680,h:780,r:40};
function motK(t){ for(let n=0;n<ML.length;n++){ if(ML[n].lay!=='card') continue; const {s,e}=ML[n]; if(t>=s-0.01&&t<=e+0.5){ window._MI=n; return eio(pr(t,s,s+0.5))*(1-eio(pr(t,e,e+0.5))); } } return 0; }   /* V4: قص الكرت الخاص بالمستخدم بس لتخطيط card — الباقي يرسمه المحرّك بمستطيلاته */
const _origDV=window.drawVideo;
/* V4: نوافذ full — الفيديو يتلاشى ويتبلّر بمكانه أول النافذة ويرجع بآخرها */
function fullK(t){ for(const m of ML){ if(m.lay!=='full') continue; if(t>=m.s-0.01&&t<=m.e+0.5) return Math.min(eio(pr(t,m.s,m.s+0.45)),1-eio(pr(t,m.e,m.e+0.45))); } return 0; }
window.drawVideo=function(t){
  const fk=fullK(t); if(fk>=0.995) return;
  if(fk>0.005){ X.save(); X.globalAlpha*=1-fk; X.filter='blur('+(fk*14).toFixed(1)+'px)'; const sv=CVR_OK; CVR_OK=false; _origDV(t); CVR_OK=sv; X.restore(); return; }
  const k=motK(t);
  if(k<=0.001){ const sv=CVR_OK; CVR_OK=false; _origDV(t); CVR_OK=sv; return; }
  const sw=VF.naturalWidth||1080, shh=VF.naturalHeight||1920;
  const ct=((window.CROPTOP||[])[window._MI]||0)*(sw/1080);
  const sc=CARD.w/sw, ch=CARD.h/sc;                       // مقطع المصدر اللي يدخل الكرت
  const sy=Math.min(Math.max(0,ct), shh-ch);
  // انتقال: من ملء الشاشة (المصدر كامل) إلى الكرت (المقطع)
  const dx=lerp(0,CARD.x,k), dy=lerp(0,CARD.y,k), dw=lerp(W,CARD.w,k), dh=lerp(H,CARD.h,k), r=CARD.r*k;
  const syk=lerp(0,sy,k), shk=lerp(shh,ch,k);
  X.save(); X.fillStyle=BG; X.fillRect(0,0,W,H); X.restore();
  X.save(); X.globalAlpha=k; if(typeof grid==='function') grid(); X.restore();
  X.save(); X.shadowColor='rgba(0,0,0,'+(0.45*k)+')'; X.shadowBlur=50*k; X.shadowOffsetY=18*k; X.fillStyle='#000'; rr(dx,dy,dw,dh,r); X.fill(); X.restore();
  X.save(); rr(dx,dy,dw,dh,r); X.clip(); X.drawImage(VF,0,syk,sw,shk,dx,dy,dw,dh); X.restore();
  X.save(); X.strokeStyle=cINK(0.14*k); X.lineWidth=3; rr(dx,dy,dw,dh,r); X.stroke(); X.restore();
};

/* الكفر بأول جزء من الثانية + بلا كرت ختام (outro يُستدعى آخر شي بكل فريم) */
const CV=R.cover||null;
window.outro=function(t){ if(!CV) return; const until=CV.until||0.5; if(t>until) return; const a=1-pr(t,until-0.17,until); if(a<=0) return;
  X.save(); X.globalAlpha=a;
  const g=X.createLinearGradient(0,0,0,H); g.addColorStop(0,'rgba(0,0,0,0.35)'); g.addColorStop(0.45,'rgba(0,0,0,0.45)'); g.addColorStop(1,'rgba(0,0,0,0.80)');
  X.fillStyle=g; X.fillRect(0,0,W,H);
  X.direction='rtl'; X.textAlign='center'; X.textBaseline='middle';
  /* V1.8: قياس العربي بالكانفس ينقص ~15٪ عن الرسم الفعلي ← نضرب ×1.17. العنوان الطويل ينقسم سطرين تلقائياً (أو مصفوفة سطور) */
  const MW=t=>X.measureText(t).width*1.17;
  let TL=[].concat(CV.title), fs=CV.size||150; X.font='900 '+fs+'px '+FONT;
  if(TL.length===1){ let f=fs; X.font='900 '+f+'px '+FONT; while(MW(TL[0])>660&&f>84){f-=6;X.font='900 '+f+'px '+FONT;}
    if(MW(TL[0])>660){ const w=TL[0].split(' '); if(w.length>1){ let best=1,bd=1e9; for(let i=1;i<w.length;i++){ const d=Math.abs(MW(w.slice(0,i).join(' '))-MW(w.slice(i).join(' '))); if(d<bd){bd=d;best=i;} }
      TL=[w.slice(0,best).join(' '),w.slice(best).join(' ')]; } } }
  X.font='900 '+fs+'px '+FONT; while(Math.max(...TL.map(MW))>660&&fs>56){fs-=6;X.font='900 '+fs+'px '+FONT;}
  /* V1.9: العنوان بس (بدون كرت الوصف — خطه صغير وصعب يتقرا) · مكانه بعيد عن الوجه قدر الإمكان:
     تحت الذقن أول خيار ← لو ما وسع (حتى بعد تصغير الخط لـ84) فوق الرأس ← وإلا أنزل مكان آمن (y ≤ 1440) */
  const SAFE_T=330, SAFE_B=1440, blk=f=>TL.length*f*1.25;
  let ty;                                   // ty = منتصف آخر سطر
  if(CV.y!=null){ ty=Math.max(360,Math.min(CV.y,1180))+(TL.length-1)*fs*1.25; }
  else { const F=CV.face||[560,1080]; let placed=false;
    for(let f=fs; f>=84 && !placed; f-=6){ const h=blk(f);
      if(F[1]+40+h<=SAFE_B){ fs=f; ty=F[1]+40+(TL.length-1)*f*1.25+f*0.62; placed=true; break; }      // تحت الذقن
      if(F[0]-30-h>=SAFE_T){ fs=f; ty=F[0]-30-f*0.62; placed=true; break; } }      // فوق الرأس
    if(!placed){ fs=Math.min(fs,96); ty=SAFE_B-fs*0.62; } }
  X.font='900 '+fs+'px '+FONT; const lh=fs*1.25;
  const draw=()=>TL.forEach((l,i)=>X.fillText(l,540,ty-(TL.length-1-i)*lh));
  X.fillStyle=WHITE;
  X.shadowColor='rgba(0,0,0,0.55)'; X.shadowBlur=26; X.shadowOffsetY=6; draw();          // ظل يفصله عن الخلفية
  X.shadowColor='rgba(255,255,255,0.32)'; X.shadowBlur=22; X.shadowOffsetY=0; draw();    // إنارة خفيفة
  X.shadowBlur=0;
  X.restore(); };
/* وقت الموشن: الرسم يشرح الكلام — الكابشن والشريط يختفون (caption.hideInMotion=false يرجّعهم) */
const inMotPad=t=>MOT.some(m=>t>=m[0]-0.05&&t<m[1]+0.15);
const _obar=window.bar; window.bar=function(t){ if(R.progressBar!==true) return; if(CAP.hideInMotion!==false&&inMotPad(t)) return; _obar(t); };   /* شريط الوقت مطفي افتراضياً — reel.json ← progressBar:true يرجّعه */
const _ocap=window.caption; window.caption=function(t){ if(CV&&t<(CV.until||0.5)-0.08) return; if(CAP.hideInMotion!==false&&inMotPad(t)) return;
  if((CAP.hide||[]).some(h=>t>=h[0]-0.05&&t<=h[1]+0.05)) return;   /* V5.2: caption.hide = [[s,e]] — لحظات المؤثر فيها نصه (Pro) */
  _ocap(t); };

/* أدوات للمشاهد (scenes.js) */
window.W_=(i,j)=>{const w=wordsOf(i);return (w[j]&&w[j].s)||0;};
/* V5.1: وقت كلمة بالنص (ما يتأثر بإعادة تقسيم الجمل): WT('تسعين') · WT('لقطة',41,2) = ثالث «لقطة» بعد ث 41 — بداية صوتها الفعلي */
window.WT=(txt,after,nth)=>{ const nz=s=>(s||'').replace(/[\u064B-\u0652\u0640]/g,'').replace(/[أإآ]/g,'ا').replace(/ة/g,'ه').replace(/ى/g,'ي');
  const q=nz(txt); let c=0; for(const cd of CAPS) for(const w of (cd.w||[])) if(w.s>=(after||0)-0.01 && nz(w.t).includes(q)){ if(c===(nth||0)) return w.s-(typeof R.syncLead==='number'?R.syncLead:0.07); c++; } return -99; };   /* V5.5: العنصر يسبق صوت الكلمة بفريمين (0.07ث) عشان يكون ظاهر لحظة سماعها — reel.json ← syncLead */
window.F_=(w,px)=>w+' '+px+'px '+FONT;
window.ap_=(t,s,d)=>ease(pr(t,s,s+(d||0.28)));
window.pill=function(txt,cx,cy,fs,fill,ink,a,sc){ if(a<=0) return; X.save();X.globalAlpha*=a;X.translate(cx,cy);X.scale(sc||1,sc||1);
  X.font=F_(800,fs);X.direction='rtl';const w=X.measureText(txt).width+fs*1.3,h=fs*1.55;
  if(fill){X.fillStyle=fill;rr(-w/2,-h/2,w,h,h/2);X.fill();} else {X.strokeStyle=ink;X.lineWidth=3;rr(-w/2,-h/2,w,h,h/2);X.stroke();}
  T(txt,0,3,F_(800,fs),ink,'center','rtl');X.restore();};
window.badge_=function(n,cx,cy,a){ if(a<=0)return; X.save();X.globalAlpha*=a;X.translate(cx,cy);X.scale(0.94+0.06*a,0.94+0.06*a);
  X.fillStyle=ACC;X.beginPath();X.arc(0,0,56,0,7);X.fill();T(String(n),0,5,F_(900,68),onACC());X.restore();};
})();
