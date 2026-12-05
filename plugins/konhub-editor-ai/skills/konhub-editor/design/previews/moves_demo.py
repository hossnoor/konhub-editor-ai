# -*- coding: utf-8 -*-
"""Demo spec for every move in studio/motion/moves (Konhub Look previews).

Each entry: id -> dict(o=<JS object literal for the move options>, bg='stage'|'video', card=(x,y,w,h) or None, dur=4.0)
Inside `o` you can use: V (stand-in talking-head video), PER (stand-in cut-out person), VAT / PAT (same at another time),
A / B (two full-frame scenes for transitions), P (palette), ctx, lt.
Times are seconds from the start of the preview.
"""

AYAH = "ٱلَّذِينَ ءَامَنُوا۟ وَتَطْمَئِنُّ قُلُوبُهُم بِذِكْرِ ٱللَّهِ ۗ أَلَا بِذِكْرِ ٱللَّهِ تَطْمَئِنُّ ٱلْقُلُوبُ"  # quran.com uthmani 13:28

T = "المونتاج الذكي يوفّر وقتك"

def big(txt, y=960, size=220):
    return f"(Y)=>ctx.text(Y,'{txt}',540,{y},{{family:'display',weight:900,size:{size},color:P.ink}})"

APP = ("(Y)=>{Y.fillStyle=P.bg;Y.fillRect(0,0,1080,1920);FX.K.glows(Y,P,lt);"
       "Y.fillStyle=P.surface;Y.beginPath();Y.roundRect(140,520,800,880,48);Y.fill();"
       "ctx.text(Y,'لوحة التحكم',540,660,{family:'display',weight:900,size:72,color:P.ink});"
       "for(let i=0;i<3;i++){Y.fillStyle='rgba(128,128,128,.18)';Y.beginPath();Y.roundRect(220,740+i*110,640,70,20);Y.fill();}"
       "Y.fillStyle=P.acc;Y.beginPath();Y.roundRect(340,1120,400,120,60);Y.fill();"
       "ctx.text(Y,'ابدأ',540,1198,{family:'body',weight:800,size:60,color:P.onAcc});}")

ARTICLE = ("(Y)=>{Y.fillStyle=P.surface;Y.fillRect(0,0,1080,1920);"
           "ctx.text(Y,'المونتاج بالذكاء الاصطناعي',540,420,{family:'display',weight:900,size:76,color:P.ink,maxWidth:900});"
           "for(let i=0;i<14;i++){Y.fillStyle='rgba(128,128,128,.22)';Y.beginPath();Y.roundRect(120+(i%3)*40,560+i*90,840-(i%3)*80,34,17);Y.fill();}}")

TR = dict(o="{s:1.5,A,B}", bg='stage')   # transitions: scene 1 then scene 2

D = {
 'caption':      dict(o=f"{{text:'{T}',s:.3,step:.5,y:1300}}", bg='video'),
 'blurIn':       dict(o="{text:'فكرة وحدة تكفي',s:.3,accent:[2]}"),
 'riseUp':       dict(o="{text:'ابدأ اليوم',s:.3,accent:[1]}"),
 'wordSwap':     dict(o="{lead:'المونتاج صار',words:['أسرع','أذكى','أسهل'],s:.3,every:.95}"),
 'focus':        dict(o="{text:'الهوك أهم ثانية بالفيديو',s:.3,seq:[0,1,3],dwell:1}"),
 'decrypt':      dict(o="{text:'كلمة السر',s:.3}"),
 'counter':      dict(o="{value:'1000',s:.3,y:900,label:'متابع جديد بيوم واحد'}", card=(110, 640, 860, 560)),
 'crossZoom': TR, 'softWipe': TR, 'iris': TR, 'whip': TR, 'zoomWipe': TR, 'dotZoom': dict(o="{s:1.5,A,B,dot:[540,900]}"),
 'pushIn':       dict(o="{s:.3,dur:2.8,draw:V}"),
 'pullOut':      dict(o="{s:.3,from:1.7,focus:[540,760],draw:V}"),
 'notifs':       dict(o="{items:[['متابع جديد','بدأ يتابعك الحين'],['تعليق','«المونتاج خرافي»'],['إعجاب','١٢٠ شخص أعجبهم الريل']],s:.3,every:.8}"),
 'highlight':    dict(o="{text:'السر بأول ثلاث ثواني',s:.3,mark:1,under:3}"),
 'shine':        dict(o="{s:.6,period:1.6,draw:(Y)=>{Y.fillStyle=P.acc;Y.beginPath();Y.roundRect(190,780,700,320,60);Y.fill();ctx.text(Y,'كون هب',540,990,{family:'display',weight:900,size:150,color:P.onAcc});}}"),
 'jcut':         dict(o="null", custom="if(lt<2){A(X);}else{B(X);} const k=ctx.at(lt,1.6,2.0); X.fillStyle=P.acc; for(let i=0;i<26;i++){const h=(20+60*Math.abs(Math.sin(i*1.7+lt*9)))*k; X.fillRect(150+i*30,1500-h/2,16,h);} ctx.text(X,'الصوت يسبق الصورة',540,1640,{family:'body',weight:800,size:54,color:P.ink,alpha:k});"),
 'matchCut':     dict(o="null", custom="const b=lt>=2; (b?B:A)(X); X.fillStyle=b?P.acc2:P.acc; X.beginPath(); X.arc(540+60*Math.sin(lt*1.5),900,170,0,6.2832); X.fill();"),
 'ramp':         dict(o="null", custom="const tau=FX.ramp(lt,{hit:2,low:.25,ramp:.4,hold:.6}); const x=980-tau*230; X.fillStyle=P.acc; X.beginPath(); X.arc(x,960,90,0,6.2832); X.fill(); ctx.text(X,'تبطيء',540,1250,{family:'display',weight:900,size:120,color:P.ink,alpha:ctx.at(lt,1.6,2)});"),
 'typewriter':   dict(o="{text:'اكتب فكرتك هني',s:.3,dur:2,x:900,size:96}"),
 'kashida':      dict(o="{text:'جميل',s:.3}"),
 'dipFade': TR, 'slideOver': TR, 'clockWipe': TR, 'slices': TR, 'glitch': dict(o="{s:1.8,A,B}"), 'flip': TR, 'lightLeak': TR,
 'handheld':     dict(o="{s:0,draw:V}"),
 'kenBurns':     dict(o="{s:0,dur:4,from:[540,960,1],to:[540,760,1.25],draw:V}"),
 'snapZoom':     dict(o="{s:1.2,to:1.25,focus:[540,760],back:3.2,draw:V}"),
 'shake':        dict(o="{s:1.2,draw:V}"),
 'rackFocus':    dict(o=f"{{s:1,dur:1,back:V,front:(Y)=>{{FX.K.chip(ctx,lt,'قريب',540,1500,{{size:70}});}},to:'back'}}"),
 'parallax':     dict(o="{s:0,dur:4,layers:[{draw:(Y)=>FX.K.scene(ctx,'',1)(Y),depth:0},{draw:(Y)=>FX.K.figure(Y,P,lt),depth:.6},{draw:(Y)=>ctx.text(Y,'عمق',540,560,{family:'display',weight:900,size:200,color:P.acc}),depth:1}]}"),
 'dollyZoom':    dict(o="{s:.5,dur:2.5,back:(Y)=>FX.K.scene(ctx,'',1)(Y),front:(Y)=>FX.K.figure(Y,P,lt)}"),
 'scrollReveal': dict(o="{text:'كل كلمة تصحى بوقتها وتشد انتباهك',s:.3,step:.3,accent:[2]}"),
 'wordDrop':     dict(o="{text:'خلّك مختلف',s:.3,accent:[1]}"),
 'rubberPop':    dict(o="{text:'واو',s:.5}"),
 'strokeFill':   dict(o="{text:'قوة',s:.3}"),
 'versus':       dict(o="{a:'يدوي',b:'ذكي',s:.3,win:1,winAt:2}"),
 'wordPath':     dict(o="{words:['فكرة','تصوير','مونتاج','نشر'],s:.3,every:.8}"),
 'lowerThird':   dict(o="{name:'سارة الأحمد',title:'صانعة محتوى',s:.4}", bg='video'),
 'checklist':    dict(o="{items:['هوك قوي','قص نظيف','كابشن واضح'],s:.4,every:.8,y:760}", card=(110, 600, 860, 640)),
 'priceTag':     dict(o="{old:'69',now:'42',unit:'ر.س',s:.3,label:'لين نهاية الأسبوع'}"),
 'ctaPulse':     dict(o="{text:'تابعني',s:.3,tap:3,y:1150,w:460}"),
 'compare':      dict(o="{s:.5,A,B}"),
 'ringStat':     dict(o="{value:87,s:.3,y:880,label:'يكملون الفيديو لآخره'}", card=(150, 560, 780, 800)),
 'barChart':     dict(o="{data:[['أحد',12],['اثنين',18],['ثلاثاء',15],['أربعاء',41],['خميس',22]],hi:3,s:.3,y0:1300,h:600,suffix:'K'}", card=(110, 460, 860, 1020)),
 'orbit':        dict(o="{s:.3,out:3.7,person:PER,video:V,words:['فكرة','قصة','هوك','نشر','تفاعل'],hi:2}"),
 'couchWall':    dict(o="{s:.3,out:3.7,person:PER,video:V,posts:[['أول ريل','١٢ ألف'],['الهوك','٤٠ ألف'],['قصتي','٩٠ ألف']],handle:'@konhub'}"),
 'uiWorld':      dict(o="{s:.3,out:3.7,person:PER,video:V,panels:[{type:'chat',text:'وش السر؟',x:260,y:520,z:.3},{type:'stat',text:'+42%',x:820,y:420,z:.7},{type:'notif',text:'متابع جديد',x:780,y:1320,z:.9},{type:'spark',x:280,y:1260,z:.5}]}"),
 'frameBreak':   dict(o="{s:.3,out:3.7,person:PER,video:V,text:'فكرة'}"),
 'headlineWall': dict(o="{s:.3,out:3.7,person:PER,video:V,items:['السر بالبداية','الهوك يبيع','القصة أهم','خلّك صادق']}"),
 'doodleBoil':   dict(o="{s:.3,out:3.7,person:PER,video:V,text:'شوف!',head:[540,760]}"),
 'coverStory':   dict(o="{s:.3,out:3.7,person:PER,video:V,title:'كون هب',issue:'العدد ١ · ديسمبر ٢٠٢٦',lines:[['٣','أسرار للهوك'],['١٠٠٪','عربي']],big:'السر بالبداية',head:[540,340]}"),
 'glassType':    dict(o="{s:.3,out:3.7,draw:V,text:'الفكرة',sub:'أهم من الأدوات'}"),
 'phoneMockup':  dict(o="{s:.3,out:3.7,video:V,title:'ريلز',handle:'@konhub'}"),
 'greenScreen':  dict(o=f"{{s:.3,out:3.7,person:PER,video:V,source:{ARTICLE},mark:[120,740,840]}}"),
 'paperCut':     dict(o="{s:.3,out:3.7,person:PER,video:V,text:'جديد'}"),
 'ijamDrop':     dict(o="{text:'نقطة تفرق',s:.3,accent:[1]}"),
 'qalamWrite':   dict(o="{text:'جميل',s:.3}"),
 'videoText':    dict(o="{text:'شوف',s:.3,out:3,video:V}"),
 'stickerFreeze':dict(o="{s:.6,out:3.3,person:PER,personAt:PAT,video:V,videoAt:VAT,text:'وقف!'}", bg='video'),
 'joinSnap':     dict(o="{text:'مونتاج',s:.3,at:1.8}"),
 'kufiGrid':     dict(o="{text:'كون هب',s:.3}"),
 'beamConnect':  dict(o="{s:.3,hub:{label:'كون هب',icon:'spark'},nodes:[{label:'الفيديو',icon:'doc'},{label:'الصوت',icon:'chat'},{label:'الكابشن',icon:'sheet'},{label:'النشر',icon:'mail'}]}"),
 'pageTurnRTL':  TR,
 'lightRays':    dict(o="{s:.3,out:3.7,person:PER,video:V,at:[540,700]}"),
 'tilt3D':       dict(o="{s:.4,out:3.1,video:V,title:'النقطة الثانية',num:'٢'}"),
 'dynamicIsland':dict(o="{s:.4,out:3.2,video:V,title:'وصلك متابع جديد',sub:'من ريل اليوم',value:1000}"),
 'redact':       dict(o="{text:'السر هو الاستمرار',s:.3,hide:[2],at:[2]}"),
 'ayahCalm':     dict(o=f"{{text:'{AYAH}',surah:'الرعد',ayah:28,ref:'13 : 28',s:.2,out:3.8,stagger:.25}}"),
 'cloneTrio':    dict(o="{s:.6,out:3.6,person:PER,personAt:PAT,video:V,videoAt:VAT,labels:['المتردد','المتحمس','الواثق']}", bg='video'),
 'nuqtaCurtain': TR,
 'dotMap':       dict(o="{s:.3,out:3.8,title:'من الرياض للعالم',from:[46.68,24.71],cities:[{name:'دبي',lon:55.27,lat:25.2,value:1200,side:'r'},{name:'القاهرة',lon:31.24,lat:30.04,value:3400,side:'l'},{name:'لندن',lon:-0.13,lat:51.5,value:900,side:'t'}],total:{value:5500,label:'مشاهدة'}}"),
 'rimOutline':   dict(o="{s:.3,out:3.7,person:PER,video:V}"),
 'craneUp':      dict(o="{s:.3,at:2.6,video:V,B:B,cards:[{label:'فكرة',value:'١'},{label:'تصوير',value:'٢'},{label:'مونتاج',value:'٣'},{label:'نشر',value:'٤'}]}"),
 'morphWord':    dict(o="{from:'خوف',to:'ثقة',s:.3,at:1.8}"),
 'terminalType': dict(o="{s:.3,out:3.8,cmd:'konhub edit reel.mov',lines:['cutting silences ... 42','captions ... done','grading ... done'],done:'Done in 48s',note:'# خلص المونتاج بدقيقة'}"),
 'glassLens':    TR,
 'lineChartDraw':dict(o="{s:.3,out:3.8,data:[200,800,1500,3200,6000,10000],labels:['ين','فب','مار','أب','ماي','يون'],title:'المتابعين',sub:'من ٢٠٠ لـ١٠ آلاف'}"),
 'girihBloom':   dict(o="{s:.3,out:3.8,video:V}"),
 'speechBubble': dict(o="{s:.4,out:3.6,text:'قلت بخاطري: خلاص',face:{x:370,y:545,w:340,h:430},thought:true}", bg='video'),
 'punchCut':     dict(o="{s:1.2,out:3,video:V,face:[540,760]}"),
 'scanLine':     TR,
 'postCard':     dict(o="{s:.3,out:3.8,text:'أول فيديو سويته طلع أحلى من توقعاتي',name:'سارة',handle:'@sara',video:V}"),
 'bodyFollow':   dict(o="{s:0,out:4,video:V}"),
 'echoStack':    dict(o="{text:'ركّز',s:.3,out:3.4}"),
 'palmHold':     dict(o="{s:.4,out:3.6,video:V,value:'42',label:'ر.س',at:[330,1300]}"),
 'bentoCut':     dict(o="{s:1.2,A,B}"),
 'receiptPrint': dict(o="{s:.3,out:3.8,items:[{name:'كاميرا',price:1200},{name:'مايك',price:350},{name:'إضاءة',price:420}],currency:'ر.س'}"),
 'searchBar':    dict(o="{s:.3,out:3.8,query:'كيف أكتب هوك قوي؟',suggestions:['كيف أكتب هوك قوي للريل','أمثلة هوك ناجحة','هوك أول ٣ ثواني'],result:{title:'ابدأ بالنتيجة',body:'قل وش بيكسب المشاهد بأول جملة'},video:V}"),
 'swishSettle':  dict(o="{s:.3,video:V}"),
 'warpWave':     dict(o="{text:'خلّها تنساب',s:.3,out:3.6,accent:[1]}"),
 'doorway':      TR,
 'pointerCursor':dict(o=f"{{s:.3,out:3.8,draw:{APP},from:[880,1600],steps:[{{to:[540,1180],dur:1,click:true}}]}}"),
 'lumaMelt':     TR,
 'motionEcho':   dict(o="{s:1.2,dur:.9,video:V,videoAt:VAT}"),
 'pixelList':    dict(o="{title:'وش تحتاج؟',items:[{text:'فكرة واضحة',at:1.2},{text:'هوك قوي',at:2},{text:'قص نظيف',at:2.8}],s:.3,out:3.8,y:640,ink:P.ink,paper:P.surface}"),
 'explode':      dict(o="{s:.3,out:3.6,labels:[{i:0,text:'الفيديو',at:1.1},{i:2,text:'الصوت',at:1.5},{i:4,text:'الكابشن',at:1.9}]}"),
 'dotMorph':     dict(o="{s:.3,out:3.8,shapes:[{at:1.3,text:'100'},{at:2.7,text:'كون هب',size:230,hi:true}]}"),
 'flowLines':    dict(o="{s:0,out:3.9,shapes:[{at:2,text:'تدفق',size:340}]}"),
 'liquidDrops':  dict(o="{s:.3,out:3.8,stages:[{at:1.1,texts:['فكرة']},{at:2.4,texts:['سريع','ذكي','قوي']}]}"),
 'voxelBuild':   dict(o="{s:.3,out:3.8,shapes:[{at:2,text:'42'}]}"),
 'voiceDraw':    dict(o="{s:.3,out:3.8,shape:'ring',env:(t)=>.35+.3*Math.abs(Math.sin(t*5.1))+.25*Math.abs(Math.sin(t*13.7+1))}"),
 'asciiReveal':  dict(o="{s:.2,at:1.6,draw:V,w:820}"),
 'wordCoaster':  dict(o="{s:0,word:'قهوة'}", dur=2.6),
}
