/* أمثلة حقيقية (V1.6) — للفهم مو للنسخ. كل مشهد يبني «الآلية» قدام المشاهد مع كلامه.
   فيديو «الأب سيل والكروس سيل»: defs · savings · crossMath   |   «جهّز سيزونك»: seasons · loop   |   «A/B تيست» (split/topIn): sameTime */

/* أدوات صغيرة استُخدمت بالأمثلة */
const CA='#3FB66B', CB='#4C7BE0';   // ألوان نسختين A/B (sameTime)
function boxI(cx,cy,s,col,a){ if(a<=0) return; X.save(); X.globalAlpha*=a; X.translate(cx,cy); X.scale(s,s);
  X.fillStyle=col; rr(-26,-18,52,40,7); X.fill(); X.fillStyle=cBG(0.35); X.fillRect(-26,-8,52,5); X.fillRect(-3,-18,6,40); X.restore(); }
function bottleI(cx,cy,s,col,a){ if(a<=0) return; X.save(); X.globalAlpha*=a; X.translate(cx,cy); X.scale(s,s);
  X.fillStyle=col; rr(-13,-14,26,36,8); X.fill(); rr(-7,-24,14,12,3); X.fill(); X.restore(); }
function strike(x1,x2,y,k,col){ if(k<=0) return; X.save(); X.strokeStyle=col||CLAY; X.lineWidth=5; X.lineCap='round';
  X.beginPath(); X.moveTo(x1,y); X.lineTo(x1+(x2-x1)*k,y); X.stroke(); X.restore(); }


/* 1) وش الفرق؟ الأب سيل = نفس المنتج بكمية أكثر · الكروس سيل = منتج ثاني له علاقة */
function defs(t){ const s=MOT[0][0], e=MOT[0][1]; if(t<s||t>e) return; panelIn(t,s,e,()=>{
  const d=ap_(t,W_(12,1)); if(d>0){ X.save(); X.globalAlpha*=d; X.fillStyle=cINK(0.15); X.fillRect(538,280,4,330); X.restore(); }
  // يمين: الأب سيل
  B.text(t,W_(9,2),'الأب سيل',740,305,{size:64,weight:900,color:ACC,align:'center',maxW:380});
  B.text(t,W_(9,2)+0.2,'نفس المنتج · كمية أكثر',740,365,{size:34,color:INK,align:'center',maxW:390});
  const q=[0,1,2].map(i=>ap_(t,i?W_(10,3)+i*0.15:W_(9,2)+0.3));
  boxI(840,465,1.7,ACC,q[0]); boxI(740,465,1.7,ACC,q[1]); boxI(640,465,1.7,ACC,q[2]);
  B.pill(t,W_(11,3),'خصم أعلى',740,570,{size:34});
  // يسار: الكروس سيل
  B.text(t,W_(12,1),'الكروس سيل',335,305,{size:64,weight:900,color:ACC,align:'center',maxW:380});
  B.text(t,W_(12,1)+0.2,'منتج إضافي له علاقة',335,365,{size:34,color:INK,align:'center',maxW:390});
  boxI(420,465,1.8,INK,ap_(t,W_(12,1)+0.3));
  const pl=ap_(t,W_(12,6)); if(pl>0) T('+',325,468,F_(900,64),ACC,'center','ltr');
  bottleI(235,470,2.0,ACC,ap_(t,W_(12,6)));
  const rel=eio(pr(t,W_(13,5),W_(13,5)+0.4)); if(rel>0){ X.save(); X.strokeStyle=ACC; X.lineWidth=4; X.setLineDash([8,7]);
    X.beginPath(); X.moveTo(420,520); X.quadraticCurveTo(330,575,235+0*rel,520); X.stroke(); X.restore();
    T('له علاقة',330,590,F_(800,32),ACC,'center','rtl'); }
});}
SCENE_LIST.push(['defs',defs]);

/* 2) 3 طلبات منفصلة ← طلب واحد فيه 3 حبات = التوفير (التكاليف تتكرر مع كل طلب) */
function savings(t){ const s=MOT[1][0], e=MOT[1][1]; if(t<s||t>e) return; panelIn(t,s,e,()=>{
  const M=W_(25,5);
  const mg=eio(pr(t,M,M+0.9));
  const xs=[815,540,265], w=260, y0=320, h=290;
  const rows=[['تسويق 50',[W_(22,1),W_(22,2),W_(22,3)]],['شحن',[W_(22,5),W_(22,6),W_(22,7)]],['تجهيز',[W_(24,1),W_(24,2),W_(24,3)]]];
  const tA=1-ap_(t,M); if(tA>0){ X.save(); X.globalAlpha*=tA; B.text(t,W_(20,4),'3 طلبات · كل طلب حبة',540,282,{size:44,weight:900,align:'center',maxW:820}); X.restore(); }
  for(let i=2;i>=0;i--){ const a=ap_(t,W_(20,4)+i*0.15); if(a<=0) continue;
    const x=lerp(xs[i],815,i?mg:0), al=i?(1-pr(t,M+0.5,M+0.9)):1; if(al<=0) continue;
    X.save(); X.globalAlpha*=a*al;
    X.save(); X.shadowColor='rgba(0,0,0,0.3)'; X.shadowBlur=20; X.fillStyle=cINK(0.09); rr(x-w/2,y0,w,h,22); X.fill(); X.restore();
    T(i===0&&mg>0.5?'طلب واحد':'طلب '+(i+1),x+w/2-22,y0+38,F_(900,34),INK,'right','rtl');
    for(let b=0;b<3;b++){ const ba=b===0?1:(i===0?pr(t,M+0.3+b*0.15,M+0.6+b*0.15):0); boxI(x+w/2-50-b*62,y0+92,1.0,ACC,ba); }
    rows.forEach(([lab,ts],r)=>{ const ra=ap_(t,ts[i]); if(ra<=0) return; const yy=y0+150+r*48;
      X.save(); X.globalAlpha*=ra; T(lab,x+w/2-22,yy,F_(800,36),INK,'right','rtl'); X.restore();
      if(i>0) strike(x+w/2-15,x-w/2+15,yy,eio(pr(t,M-0.1+r*0.1,M+0.25+r*0.1))); });
    X.restore(); }
  const S=W_(26,1);
  const sa=ap_(t,M+0.8); if(sa>0){ X.save(); X.globalAlpha*=sa;
    T('طلب واحد · 3 حبات',815,282,F_(900,40),INK,'center','rtl');
    X.save(); X.fillStyle=cINK(0.06); X.strokeStyle=ACC; X.lineWidth=4; rr(140,y0,480,h,22); X.fill(); X.stroke(); X.restore();
    T('التوفير',600,y0+44,F_(900,48),ACC,'right','rtl');
    const L=[['تسويق 50 × 2','100 ريال'],['شحن × 2',''],['تجهيز × 2','']];
    L.forEach(([a1,a2],r)=>{ const k=ap_(t,M+1.0+r*0.25); if(k<=0) return; const yy=y0+120+r*54; X.save(); X.globalAlpha*=k;
      T(a1,600,yy,F_(800,38),INK,'right','rtl'); if(a2) T(a2,165,yy,F_(900,40),ACC,'left','rtl'); X.restore(); });
    const g=ap_(t,S); if(g>0){ X.save(); X.globalAlpha*=g; X.strokeStyle=ACC; X.lineWidth=7; rr(128,y0-12,504,h+24,28); X.stroke(); X.restore(); }
    X.restore(); }
});}
SCENE_LIST.push(['savings',savings]);

/* 3) الكروس سيل بالأرقام: تكلفة 10 · يُباع 50 · عرضك 20 → الجزء فوق التكلفة = ربحك 10 → × 1000 = 10,000 */
function crossMath(t){ const s=MOT[2][0], e=MOT[2][1]; if(t<s||t>e) return; panelIn(t,s,e,()=>{
  B.text(t,s+0.45,'الكروس سيل بالأرقام',945,282,{size:42,weight:900,maxW:440});
  const base=560, k=3.8, bw=96;
  const bars=[{x:895,v:10,lab:'التكلفة',ts:W_(39,5),c:cINK(0.45)},{x:775,v:50,lab:'السعر المعتاد',ts:W_(40,6),c:cINK(0.16)},{x:655,v:20,lab:'عرضك',ts:W_(41,3),c:ACC}];
  X.save(); X.fillStyle=cINK(0.25); X.fillRect(590,base,360,3); X.restore();
  bars.forEach(b=>{ const g=eio(pr(t,b.ts,b.ts+0.5)); if(g<=0) return; const hh=b.v*k*g;
    X.save(); X.fillStyle=b.c; rr(b.x-bw/2,base-hh,bw,hh,12); X.fill(); X.restore();
    T(String(Math.round(b.v*g)),b.x,base-hh-26,F_(900,40),b.c===ACC?ACC:INK,'center','ltr');
    T(b.lab,b.x,base+30,F_(800,22),MUT,'center','rtl'); });
  const ex=ap_(t,W_(42,1)); if(ex>0) pill('عرض خاص',655,base-20*k-80,26,ACC,onACC(),ex);
  // الربح = الجزء من عرضك فوق خط التكلفة
  const pf=eio(pr(t,W_(44,3)-0.4,W_(44,3)+0.1)); if(pf>0){ const yc=base-10*k, yo=base-20*k;
    X.save(); X.globalAlpha*=pf; X.strokeStyle=INK; X.lineWidth=3; X.setLineDash([8,6]); X.beginPath(); X.moveTo(950,yc); X.lineTo(600,yc); X.stroke(); X.setLineDash([]);
    X.fillStyle='rgba(255,255,255,0.28)'; rr(655-bw/2,yo,bw,yc-yo,8); X.fill();
    T('ربح 10',575,(yc+yo)/2,F_(900,32),ACC,'right','rtl'); X.restore(); }
  // يسار: المعادلة
  B.text(t,W_(44,3),'ربحك 10 ريال بكل طلب',140,335,{size:40,weight:900,align:'left',maxW:400});
  B.text(t,W_(45,1),'× 1000 أوردر',140,392,{size:36,color:MUT,align:'left',maxW:400});
  B.counter(t,W_(45,1)+0.2,W_(45,4),10000,140,465,{size:92,color:ACC,align:'left'});
  B.text(t,W_(45,6),'ريال ربح صافي',140,535,{size:36,align:'left',maxW:400});
  B.text(t,W_(47,4),'الشحن والتسويق مدفوعة أصلاً',140,580,{size:28,color:MUT,align:'left',maxW:420});
});}
SCENE_LIST.push(['crossMath',crossMath]);

/* 1) السيزونات ورا بعض — ابدأ قبلها بـ60 يوم (panel يتحمّل y 260–540) */
function seasons(t){ const s=MOT[0][0], e=MOT[0][1]; if(t<s||t>e) return; panelIn(t,s,e,()=>{
  B.text(t,s+0.45,'السيزونات ورا بعض',945,290,{size:44,weight:900,maxW:440});
  const y=410, xR=920, xL=140;
  const L=eio(pr(t,s+0.5,s+1.1)); if(L>0){ X.save(); X.strokeStyle=cINK(0.28); X.lineWidth=6; X.lineCap='round';
    X.beginPath(); X.moveTo(xR,y); X.lineTo(xR-(xR-xL)*L,y); X.stroke(); X.restore(); }
  const a=ap_(t,W_(4,1)); if(a>0){ X.save(); X.globalAlpha*=a; X.fillStyle=ACC; X.beginPath(); X.arc(xR,y,15,0,7); X.fill();
    T('ابدأ',xR,y-42,F_(900,32),ACC,'center','rtl'); X.restore(); }
  const br=eio(pr(t,W_(4,1)+0.1,W_(4,2)+0.3)); if(br>0){ X.save(); X.strokeStyle=ACC; X.lineWidth=4; X.setLineDash([10,8]);
    const x1=xR, x2=xR-(xR-600)*br; X.beginPath(); X.moveTo(x1,y+40); X.lineTo(x2,y+40); X.stroke(); X.setLineDash([]);
    if(br>0.6) T('60 يوم',(xR+600)/2,y+78,F_(900,38),ACC,'center','rtl'); X.restore(); }
  const dots=[[540,'اليوم الوطني',W_(7,3),-1],[380,'الجمعة البيضاء',W_(7,5),1],[220,'نهاية السنة',W_(8,1),-1]];
  dots.forEach(([x,txt,ts,side])=>{ const k=ap_(t,ts); if(k<=0) return; X.save(); X.globalAlpha*=k;
    X.fillStyle=INK; X.beginPath(); X.arc(x,y,12+3*k,0,7); X.fill();
    T(txt,x,y+side*48,F_(800,32),INK,'center','rtl'); X.restore(); });
  const c=ap_(t,W_(8,3)); if(c>0){ X.save(); X.globalAlpha*=c; X.strokeStyle=CLAY; X.lineWidth=4; rr(110,y-82,520,164,34); X.stroke();
    T('متقاربة جداً',370,y+118,F_(900,36),CLAY,'center','rtl'); X.restore(); }
});}
SCENE_LIST.push(['seasons',seasons]);

/* 3) الدورة: الميديا باير يلقى إعلان ناجح ← الفريق ← نسخ جديدة */
function loop(t){ const s=MOT[2][0], e=MOT[2][1]; if(t<s||t>e) return; panelIn(t,s,e,()=>{
  const N=[{x:820,lab:'الميديا باير',sub:'إعلان ناجح',ts:W_(35,2),ic:'chart'},
           {x:540,lab:'الفريق',sub:'يستنسخ منه',ts:W_(36,2),ic:'person'},
           {x:260,lab:'نسخ جديدة',sub:'هوك · Voiceover',ts:W_(38,4),ic:'box'}];
  N.forEach((n,i)=>{ B.card(t,n.ts,n.x-125,300,250,140,{fill:i===2?ACC:cINK(0.09),r:22},()=>{
      B.icon(t,n.ts,n.ic,n.x,336,{size:20,color:i===2?onACC():ACC});
      T(n.lab,n.x,380,F_(900,34),i===2?onACC():INK,'center','rtl');
      T(n.sub,n.x,418,F_(700,26),i===2?onACC():MUT,'center','rtl'); });
    if(i<2) B.arrow(t,N[i+1].ts-0.25,n.x-135,370,N[i+1].x+135,370,{color:cINK(0.5),width:5}); });
  // يرجع يجرّب — سهم دائري تحت
  const r=eio(pr(t,W_(39,0),W_(39,0)+0.6)); if(r>0){ X.save(); X.strokeStyle=ACC; X.lineWidth=4; X.setLineDash([10,8]);
    X.beginPath(); X.moveTo(260,450); X.quadraticCurveTo(540,450+60*r,260+(820-260)*r,450); X.stroke(); X.setLineDash([]); X.restore();
    if(r>0.8) T('ويرجع يجرّب',540,520,F_(800,32),ACC,'center','rtl'); }
});}
SCENE_LIST.push(['loop',loop]);

/* 3) اختبر بنفس اللحظة — مو فترة ورا فترة */
function sameTime(t){ const s=MOT[2][0], e=MOT[2][1]; if(t<s||t>e) return; topIn(t,s,e,()=>{
  B.text(t,s+0.4,'أفضل طريقة للاختبار',540,255,{size:64,weight:900,align:'center',maxW:880});
  const X0=150, X1=960, lane=(y,x0,x1,col,L,ts,dur)=>{ const k=eio(pr(t,ts,ts+(dur||0.6))); if(k<=0) return;
    X.save(); X.fillStyle=col; const w=(x1-x0)*k; rr(x1-w,y-18,w,36,18); X.fill();
    T(L,x1-26,y+2,F_(900,26),'#FFFFFF','center','ltr'); X.restore(); };
  // ✓ بنفس اللحظة
  const a1=ap_(t,W_(30,1)); if(a1>0){ X.save(); X.globalAlpha*=a1;
    T('بنفس اللحظة',X1-60,345,F_(900,46),INK,'right','rtl'); X.restore(); B.mark(t,W_(30,1)+0.1,'v',X1-20,342,{size:18,width:7}); }
  lane(410,X0,X1,CA,'A',W_(30,1)+0.15,0.7); lane(462,X0,X1,CB,'B',W_(30,1)+0.25,0.7);
  // ✕ فترة ورا فترة
  const a2=ap_(t,W_(31,0)); if(a2>0){ X.save(); X.globalAlpha*=a2;
    T('فترة ورا فترة',X1-60,585,F_(900,46),INK,'right','rtl'); X.restore(); }
  B.mark(t,W_(31,6),'x',X1-20,582,{size:16,width:7});
  lane(650,555,X1,CA,'A',W_(31,1),0.5); lane(650,X0,545,CB,'B',W_(31,5),0.5);
  const m=ap_(t,W_(31,3)); if(m>0){ X.save(); X.globalAlpha*=m; X.strokeStyle=cINK(0.4); X.lineWidth=3; X.setLineDash([8,8]);
    X.beginPath(); X.moveTo(550,620); X.lineTo(550,690); X.stroke(); X.restore(); }
  const g=ap_(t,W_(32,2)); if(g>0){ X.save(); X.globalAlpha*=g;
    T('الظروف تتغيّر بين الفترتين',540,750,F_(800,42),CLAY,'center','rtl');
    T('ويكند · عروض · موسم',540,815,F_(700,34),MUT,'center','rtl'); X.restore(); }
});}
SCENE_LIST.push(['sameTime',sameTime]);


/* ───────── أمثلة V1.1 (أقدم — أسلوب عرض أكثر من شرح) ───────── */
/* مثال حقيقي من فيديو «كتف قانوني» (V1.1) — للفهم مو للنسخ: كل مشهد مبني من معنى جملته */

/* 1) رقم 1 ← رقم 2 : منصة */
function podium(t){ if(t<7.10||t>11.74) return; panelIn(t,7.10,11.74,()=>{
  const base=490, b1={x:590,w:250,top:345}, b2={x:240,w:250,top:405};
  const g=ap_(t,7.55,0.35);
  [[b1,'1'],[b2,'2']].forEach(([b,n])=>{ const h=(base-b.top)*g; X.fillStyle=n==='1'?cINK(0.16):cINK(0.09); rr(b.x,base-h,b.w,h,14); X.fill();
     if(g>0.6) T(n,b.x+b.w/2,base-h/2+4,F_(900,70),cINK(0.85*pr(g,0.6,1))); });
  X.fillStyle=cINK(0.25); X.fillRect(200,base,680,4);
  const mv=eio(pr(t,W_(1,3),W_(1,3)+0.45));                      // «2»
  const x=lerp(b1.x+b1.w/2,b2.x+b2.w/2,mv), top=lerp(b1.top,b2.top,mv), y=top-38-Math.sin(mv*Math.PI)*24;
  pill('أنت',x,y,38,ACC,onACC(),ap_(t,7.75));
  const r=ap_(t,W_(1,8),0.3);                                      // «رقم 1»
  pill('منافسك',b1.x+b1.w/2,b1.top-38-(1-r)*30,36,null,INK,r);
});}
SCENE_LIST.push(['podium',podium]);

/* 2) ختم «كتف قانوني» فوق الراس — V1.7: y=340 (كان 250 = تحت أزرار المنصات) */
function stampKK(t){ const s0=W_(3,1); if(t<s0||t>25.76) return; const k=pr(t,s0,s0+0.22), o=1-pr(t,25.5,25.76); if(k<=0)return;
  const sc=lerp(1.35,1,ease(k)); X.save();X.globalAlpha*=cl(k*2,0,1)*o;X.translate(540,340);X.rotate(-6*Math.PI/180);X.scale(sc,sc);
  X.font=F_(900,78);X.direction='rtl';const tw=X.measureText('كتف قانوني').width,w=tw+96,h=134;
  X.fillStyle=cBG(0.55);rr(-w/2,-h/2,w,h,22);X.fill();
  X.strokeStyle=ACC;X.lineWidth=8;rr(-w/2,-h/2,w,h,22);X.stroke();X.lineWidth=3;rr(-w/2+13,-h/2+13,w-26,h-26,14);X.stroke();
  T('كتف قانوني',0,6,F_(900,78),ACC,'center','rtl');X.restore();
  const rk=pr(t,s0+0.2,s0+0.9); if(rk>0&&rk<1){X.save();X.globalAlpha=(1-rk)*0.4;X.strokeStyle=ACC;X.lineWidth=5;X.beginPath();X.ellipse(540,340,200+rk*140,70+rk*50,0,0,7);X.stroke();X.restore();} }
SCENE_LIST.push(['stampKK',stampKK]);

/* 3) السبب 1: منتج سهل توفّره ← أي تاجر يجيبه ← بلا ميزة */
function store(cx,cy,a){ if(a<=0)return; X.save();X.globalAlpha*=a;X.translate(cx,cy+(1-a)*14);
  X.fillStyle=cINK(0.10);rr(-46,-30,92,62,12);X.fill();
  X.fillStyle=ACC;X.beginPath();X.moveTo(-54,-26);X.lineTo(54,-26);X.lineTo(44,-46);X.lineTo(-44,-46);X.closePath();X.fill();
  X.strokeStyle=cINK(0.8);X.lineWidth=4;rr(-16,-2,32,26,4);X.stroke();X.restore();}
function reason1(t){ if(t<25.78||t>41.98) return; panelIn(t,25.78,41.98,()=>{
  badge_(1,880,318,ap_(t,26.3));
  const a=ap_(t,W_(4,8)); if(a>0) T('منتج سهل توفّره',800,320+(1-a)*12,F_(900,62),INK,'right','rtl');
  const sa=1-pr(t,W_(6,5)-0.25,W_(6,5));                           // يختفون عند «مزايا»
  if(sa>0){ X.save();X.globalAlpha*=sa;
    for(let i=0;i<5;i++){ X.save();X.translate(800-i*150,425);X.scale(1.25,1.25); store(0,0,ap_(t,W_(5,4)+i*0.07,0.25)); X.restore(); }
    X.restore(); }
  const m=ap_(t,W_(6,5));
  if(m>0){ X.save();X.globalAlpha*=m; X.translate(0,(1-m)*12);
    X.strokeStyle=CLAY;X.lineWidth=9;X.lineCap='round';const cx=830,cy=420;
    X.beginPath();X.moveTo(cx-20,cy-20);X.lineTo(cx+20,cy+20);X.moveTo(cx+20,cy-20);X.lineTo(cx-20,cy+20);X.stroke();
    T('بلا أي ميزة خاصة فيك',780,423,F_(800,52),INK,'right','rtl'); X.restore(); }
});}
SCENE_LIST.push(['reason1',reason1]);

/* 4) السبب 2: هامش ربح عالي جداً */
function reason2(t){ if(t<41.98||t>48.11) return; panelIn(t,41.98,48.11,()=>{
  badge_(2,880,318,ap_(t,42.4));
  const a=ap_(t,W_(7,5)); if(a>0) T('هامش ربح عالي',800,320+(1-a)*12,F_(900,62),INK,'right','rtl');
  const g=ap_(t,W_(7,5)+0.1,0.3); if(g<=0) return;
  X.save();X.globalAlpha*=g; const x0=200,x1=900,y=420,h=46;
  X.fillStyle=cINK(0.10);rr(x0,y-h/2,x1-x0,h,h/2);X.fill();
  const f=eio(pr(t,W_(7,7),W_(7,8)+0.25));                          // «عالي جداً»
  const fw=(x1-x0)*lerp(0.25,0.94,f); X.fillStyle=ACC;rr(x1-fw,y-h/2,fw,h,h/2);X.fill();
  T('ربحك',x1-22,y+3,F_(800,32),onACC(),'right','rtl');
  const r=ap_(t,W_(7,10)); if(r>0) T('على نفس المنتج',x1,y+54,F_(700,34),MUT,'right','rtl');
  X.restore();
});}
SCENE_LIST.push(['reason2',reason2]);

/* 5) أنت 5 آلاف برقم ↔ هو 5 آلاف بالنص ← الفرق */
function compare(t){ if(t<74.79||t>81.83) return; panelIn(t,74.79,81.83,()=>{
  const cols=[{x0:570,x1:930,who:'أنت',n:W_(13,3),bar:W_(14,2),k:1,lab:'سعرك'},{x0:150,x1:510,who:'هو',n:W_(13,9),bar:W_(14,5),k:0.5,lab:'بالنص'}];
  cols.forEach((c,i)=>{ const a=ap_(t,75.0+i*0.12); if(a<=0) return; X.save();X.globalAlpha*=a;
    T(c.who,c.x1,300,F_(900,56),i?INK:ACC,'right','rtl');
    const q=ap_(t,c.n); if(q>0) pill(i?'15,000 قطعة':'5,000 قطعة',c.x0+(c.x1-c.x0)*0.36,302,34,cINK(0.10),INK,q);
    const y=395,h=50; X.fillStyle=cINK(0.08);rr(c.x0,y-h/2,c.x1-c.x0,h,12);X.fill();
    const g=eio(pr(t,c.bar,c.bar+0.35)); const w=(c.x1-c.x0)*lerp(1,c.k,g)*ap_(t,W_(14,2),0.3);
    X.fillStyle=i?cINK(0.75):ACC; rr(c.x1-w,y-h/2,w,h,12);X.fill();
    if(g>0.2||i===0) { const la=i?pr(g,0.2,0.6):ap_(t,W_(14,2)); if(la>0) T(c.lab,c.x1-12,y+58,F_(800,36),MUT,'right','rtl'); }
    X.restore(); });
  const d=ap_(t,W_(15,3));                                           // «الفرق»
  if(d>0){ const c=cols[1], x0=c.x0, xm=c.x0+(c.x1-c.x0)*0.5, y=395; X.save();X.globalAlpha*=d;
    X.setLineDash([12,9]);X.strokeStyle=ACC;X.lineWidth=4;rr(x0+2,y-27,xm-x0-8,54,12);X.stroke();X.setLineDash([]);
    T('الفرق',(x0+xm)/2,y+3,F_(900,38),ACC,'center','rtl');X.restore(); }
});}
SCENE_LIST.push(['compare',compare]);

/* 6) الفرق يروح وين؟ ينزّل السعر · يجلد فيه بالتسويق */
function arrowDown(x,y,c){X.save();X.strokeStyle=c;X.lineWidth=6;X.lineCap='round';X.lineJoin='round';
  X.beginPath();X.moveTo(x,y-18);X.lineTo(x,y+16);X.moveTo(x-13,y+4);X.lineTo(x,y+18);X.lineTo(x+13,y+4);X.stroke();X.restore();}
function mega(x,y,c){X.save();X.fillStyle=c;X.beginPath();X.moveTo(x+18,y-8);X.lineTo(x-12,y-22);X.lineTo(x-12,y+22);X.lineTo(x+18,y+8);X.closePath();X.fill();
  X.fillRect(x+16,y-9,10,18);X.restore();}
function gapSplit(t){ if(t<81.83||t>90.05) return; panelIn(t,81.83,90.05,()=>{
  pill('الفرق',540,298,44,ACC,onACC(),ap_(t,82.2));
  const items=[{cx:740,s:W_(16,6),txt:'ينزّل السعر',ic:'down'},{cx:340,s:W_(17,3),txt:'يجلد فيه بالتسويق',ic:'mega'}];
  items.forEach(it=>{ const k=ap_(t,it.s-0.15,0.3); if(k<=0) return;
    X.save();X.globalAlpha*=k; X.strokeStyle=cINK(0.35);X.lineWidth=4;X.lineCap='round';
    const L=eio(pr(t,it.s-0.15,it.s+0.15)); X.beginPath();X.moveTo(540+(it.cx>540?60:-60),330);X.lineTo(lerp(540,it.cx,L),lerp(330,368,L));X.stroke();
    const w=400,h=100,y=420+(1-k)*12; X.fillStyle=cINK(0.10);rr(it.cx-w/2,y-h/2,w,h,20);X.fill();
    if(it.ic==='down') arrowDown(it.cx+w/2-44,y,ACC); else mega(it.cx+w/2-50,y,ACC);
    T(it.txt,it.cx+w/2-90,y+3,F_(800,40),INK,'right','rtl'); X.restore(); });
});}
SCENE_LIST.push(['gapSplit',gapSplit]);
