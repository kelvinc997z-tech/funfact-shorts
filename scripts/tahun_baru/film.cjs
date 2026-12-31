const{createCanvas,GlobalFonts,Path2D}=require('@napi-rs/canvas'),fs=require('fs'),{caps,S}=require('./timeline.json')
for(const [file,name] of [['open-sans/OpenSans-ExtraBold.ttf','Strong'],['open-sans/OpenSans-Semibold.ttf','Body'],['noto/NotoSerifDisplay-BoldItalic.ttf','Poem']])if(!GlobalFonts.registerFromPath('/usr/share/fonts/truetype/'+file,name))throw Error(file)
const W=1080,H=1920,canvas=createCanvas(W,H),pi=Math.PI,tau=2*pi,{sin,cos,pow,exp}=Math,ink='#10182e',gold='#ffd585',cream='#fff4d7',teal='#52bfb6'
let c=canvas.getContext('2d'),seed=945
const rand=()=>((seed=seed*16807%2147483647)/2147483647), clamp=x=>Math.min(1,Math.max(0,x)),ease=x=>clamp(x)**2*(3-2*clamp(x))
function grad(x,y,u,v,...cols){let g=c.createLinearGradient(x,y,u,v);cols.forEach((a,i)=>g.addColorStop(i/(cols.length-1),a));return g}
function rect(x,y,w,h,col,r=0){c.fillStyle=col;if(!r)c.fillRect(x,y,w,h);else{c.beginPath();c.roundRect(x,y,w,h,r);c.fill()}}
function dot(x,y,r,col,b=r){c.beginPath();c.ellipse(x,y,r,b,0,0,tau);c.fillStyle=col;c.fill()}
function halo(x,y,r,col){let g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,col);g.addColorStop(1,col.slice(0,7)+'00');rect(x-r,y-r,2*r,2*r,g)}
function path(s,col,w=0){const p=new Path2D(s);if(w){c.strokeStyle=col;c.lineWidth=w;c.lineCap='round';c.stroke(p)}else{c.fillStyle=col;c.fill(p)}}
function line(x,y,u,v,col,w=2){c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.lineWidth=w;c.lineCap='round';c.strokeStyle=col;c.stroke()}
function frame(x,y,k,ang,f){c.save();c.translate(x,y);c.scale(k,k);c.rotate(ang);f();c.restore()}
function txt(m,x,y,size,col=cream,font='Strong',limit=990){c.fillStyle=col;c.font=size+'px '+font;c.textAlign='center';c.textBaseline='middle';c.fillText(m,x,y,limit)}
function layer(fn){const b=createCanvas(W,H),old=c;c=b.getContext('2d');fn();c=old;return b}
function arch(x,y,w,h,col){path('M'+(x-w/2)+' '+(y+h)+'v-'+(h-w*.65)+'q0 -'+w*.35+' '+w*.5+' -'+w*.65+'q'+w*.5+' '+w*.3+' '+w*.5+' '+w*.65+'V'+(y+h)+'Z',col)}
function mosque(x,y,k){frame(x,y,k,0,()=>{
 for(let X of [-360,360])frame(X,-12,1,0,()=>{
 rect(-28,-513,56,525,grad(-28,0,28,0,'#a46e57','#573747','#221d38',ink))
 for(let j of [-402,-514]){rect(-45,j,90,14,gold,4);rect(-35,j+14,70,12,'#35233a');for(let l=-1;l<=1;l++)arch(l*17,j+36,8,33,'#ffcc80')}
 path('M-42 -516 Q-22 -566 0 -642 Q19 -565 42 -516Z',grad(-40,0,45,0,gold,'#a95d43','#392439'));line(0,-641,0,-675,gold,3);dot(0,-650,7,gold)
 })
 function dome(X,Y,K){frame(X,Y,K,0,()=>{
 path('M-164 0 C-222 -127 -63 -139 0 -235 C63 -139 222 -127 164 0Z',grad(-187,-90,184,-80,'#f6b960','#a66448','#4e3440','#18223c'))
 for(let i=-4;i<=4;i++)path('M0 -235 C'+i*14+' -149 '+i*52+' -116 '+i*39+' 0','#ffcc7359',2)
 for(let i=0;i<3;i++)rect(-176,-10+i*8,352,3,gold)
 line(0,-235,0,-309,gold,4);dot(0,-251,10,gold);dot(0,-279,6,gold)
 path('M-15 -325 A17 17 0 1 0 13 -325 A15 15 0 0 1 -15 -325',gold)
 rect(-163,7,326,96,'#412739');for(let i=-5;i<=5;i++)arch(i*27,26,13,37,gold)
 })}
 dome(0,-240,1.17);dome(-242,-170,.5);dome(242,-170,.5)
 rect(-338,-166,676,180,grad(0,-170,0,0,'#62404a','#191d34'))
 for(let i=-5;i<=5;i++){arch(i*60,-142,49,142,'#b4774c');arch(i*60,-133,40,134,grad(0,-138,0,1,'#f79a43',cream));line(i*60,-117,i*60,5,'#8f5944',3)}
 rect(-120,-216,240,223,'#261c33');rect(-126,-220,252,8,gold);arch(0,-207,205,212,'#9c6545');arch(0,-194,181,200,ink);arch(0,-179,148,186,grad(0,-188,0,10,'#dc763d','#fff1a4'));line(0,-174,0,0,'#aa6c4a',4)
 rect(-411,0,822,19,'#100f24');rect(-428,19,856,4,'#e9b06a')
})}
function city(dawn){return layer(()=>{
 seed=413;rect(0,0,W,H,grad(0,0,0,1320,...(dawn?['#18213f','#584461','#ef8768','#f3b971']:['#060d24','#132544','#315379','#f99860'])));
 halo(590,1150,654,dawn?'#ffdf8599':'#ff994440')
 for(let i=0;i<550;i++){let x=rand()*W,y=rand()*1020;dot(x,y,rand()*2,'#fff3c395')}
 for(let i=0;i<19;i++)dot(rand()*W,520+rand()*540,rand()*340,'#eab0950d',rand()*22)
 for(let i=0;i<3;i++){let X=0;while(X<W){let w=30+rand()*86,y=955+i*87+rand()*127;let col=['#57485e','#37334c','#191f36'][i];rect(X,y,w,1320-y,col);path('M'+X+' '+y+'l'+w/2+' -33l'+w/2+' 33Z',col);for(let j=0;j<9;j++)if(rand()<.52)rect(X+10+j%3*w*.24,y+12+Math.floor(j/3)*31,6,14,rand()>.53?'#feb462':'#c1865e');X+=w*.98}}
 mosque(518,1235,1.04)
 rect(0,1260,W,670,grad(0,1260,0,1820,'#20243a','#13243a','#0b1426'))
 for(let i=0;i<1750;i++){let x=rand()*W,y=1260+rand()*620;rect(x,y,3+rand()*58,rand()*4,rand()>.8?'#f4c88750':'#7298af32')}
 for(let x of [140,224,490,540,585,782,883])for(let i=0;i<46;i++){let w=rand()*54;rect(x-w+rand()*30,1262+rand()*320,w,2+rand()*4,'#ffbd635d')}
})}
const night=city(false),dusk=city(true)
function burst(t,x,y,size,off=0){
 if(t<0||t>2.7)return
 frame(x,y,1,off,()=>{const e=1-exp(-t*2.1);halo(0,0,380, '#ffb75429')
 for(let j=0;j<89;j++){let a=j*2.4,r=size*(.58+.42*sin(j*99)**2);let d=r*e,b=r*(1-exp(-Math.max(0,t-.17)*2.1)),gravity=t*t*50
 c.globalAlpha=clamp((2.4-t-.44*sin(j*9))*.82)*(.72+.28*sin(18*t+j))
 line(b*cos(a),b*sin(a)+gravity-12,d*cos(a),d*sin(a)+gravity,j%3?'#ffac63':'#fff4be',2.4)
 dot(d*cos(a),d*sin(a)+gravity,j%3?2.6:4,cream)}
 c.globalAlpha=1;halo(0,0,150*exp(-t*2),'#fff6c4d0')})
}
function cup(X,Y,k,t){frame(X,Y,k,0,()=>{
 dot(0,116,196,'#110e20a0',39);dot(0,93,175,'#9d7356',35);dot(0,88,172,'#f7d396',30);dot(0,89,139,'#bb7755',22)
 path('M117 -42 C223 -66 172 73 97 57','#c68750',30)
 path('M117 -45 C223 -69 172 70 97 54','#ffe3a3',16)
 path('M-127 -63 Q-113 98 -44 100 H44 Q113 98 127 -63 Z',grad(-118,0,123,0,'#be7550','#ffe6a9','#f2bc80','#9a4c34'))
 dot(0,-65,127,cream,33);dot(0,-64,118,'#8d4c30',26);dot(0,-59,108,'#461f1a',21)
 for(let i=-1;i<2;i++)for(let j=1;j<6;j++){
 let z=sin(t*1.4+i+j*.07)*42,l=i*46+j*2;path('M'+l+' -92 c'+z+' -63 '+(-z*1.6)+' -85 0 -167 s'+z+' -99 '+z*.56+' -146',grad(0,-90,0,-395,'#ffefcf19','#ffefcf0d','#ffefcf00'),6+j*1.5)}
})}
function table(t){
 rect(-100,1025,1280,960,grad(0,1010,0,1660,'#b36a3d','#61302a','#251423','#101228'))
 for(let i=0;i<78;i++){let y=1034+i*6.9;line(0,y,1080,y+sin(i)*10,'#ffc26618',2)}
 for(let i=-4;i<6;i++)line(540+i*153,1026,540+i*357,1820,'#220f1a72',4)
 halo(510,984,550,'#ffc57646')
 cup(700,1090,.8,t);cup(324,1180,1.14,t+3)
}
function windowFrame(t){
 for(let i of [0,1])frame(i*1080,0,1,0,()=>{if(i)c.scale(-1,1)
 rect(0,0,112,1450,grad(0,0,114,0,'#130e1d','#6b3331','#291826','#dd8549'))
 for(let k=0;k<3;k++)line(17+k*26,0,17+k*26,1250,'#110f21',6)
 path('M0 0 H540 V219 Q427 341 312 367 Q117 427 112 701 H0Z','#151325')
 path('M105 701 Q117 427 312 367 Q427 341 540 219','#cc8743',7)
 })
}
function clock(t){
 dot(0,21,326,ink);dot(0,0,322,grad(-300,-290,310,295,'#f6d99c','#865339','#eed297','#a35c36'));dot(0,0,302,ink);dot(0,0,285,grad(0,-280,0,290,'#ffebb2','#e3b373'))
 for(let i=0;i<60;i++)frame(0,0,1,i*pi/30,()=>line(0,-272,0,i%5?-260:-244,ink,i%5?2:6))
 for(let i=1;i<13;i++)txt(i+'',212*sin(i*pi/6),-212*cos(i*pi/6),46,ink,'Strong')
 for(let [a,len,w,col] of [[-.01,144,19,ink],[-.09,212,11,'#614337'],[(54+Math.floor(t))*pi/30,236,5,'#b43121']])frame(0,0,1,a,()=>line(0,29,0,-len,col,w));dot(0,0,17,gold);dot(0,0,10,ink)
}
function calendar(u){
 const flip=ease((u-2.63)/.57),h=flip>.5
 rect(-313,-239,626,538,'#674530',36)
 for(let j=3;j>=0;j--)rect(-310,-245+j*9,620,506,'#c59a66',31)
 c.save();c.scale(Math.max(.012,Math.abs(cos(pi*flip))),1)
 rect(-312,-249,624,509,cream,32);rect(-312,-249,624,132,h?'#14746c':'#b04436',28);rect(-312,-186,624,68,h?'#14746c':'#b04436')
 txt(h?'HIJRIAH':'MASEHI',0,-177,50)
 txt('1',0,6,198,ink);txt(h?'MUHARAM':'JANUARI',0,172,76,ink)
 c.restore()
 for(let x=-240;x<260;x+=80){dot(x,-220,14,ink);rect(x-9,-283,18,68,gold,9)}
}
function phone(t,u,active){
 for(let i=0;i<3;i++){let p=(t*.72+i/3)%1;c.save();c.globalAlpha=1-p;dot(0,0,255+p*245,'#54ebba22');c.restore()}
 rect(-212,-357,424,735,'#090d17',68);rect(-209,-360,418,726,grad(-180,-340,180,374,gold,'#483a48',cream),69)
 rect(-201,-350,402,707,'#060d19',62);rect(-190,-339,380,685,grad(0,-339,0,333,'#15314a','#166764','#112936'),55)
 rect(-60,-327,120,29,'#071421',20);dot(0,-149,92,'#f8ddab');txt('I',-4,-147,108,'#9b573c','Poem')
 txt('Ibu',0,18,79);txt(active?'Tersambung':'Memanggil…',0,95,34,'#bcead7','Body')
 if(active){for(let j=-10;j<=10;j++){let a=5+22*sin(t*7+j)**4;line(j*10,164-a,j*10,164+a,teal,6)}}
 dot(0,253,55,active?'#d55146':'#2caf86')
 frame(0,253,1,active?2.32:0,()=>path('M-27 -26 Q-18 -34 -12 -18 L-9 -11 Q-9 -7 -15 -4 Q-8 11 5 15 L13 8 Q18 8 30 16 Q30 24 19 29 Q-22 24 -30 -17Z',cream))
 rect(-61,326,122,5,cream,3)
}
function sky(t,k,day=false,dx=0,dy=0,fire=false){
 frame(540+dx,950+dy,k,0,()=>{
 c.translate(-540,-950);c.drawImage(day?dusk:night,0,0)
 if(fire){burst(t+.36,253,493,285);burst(t-.49,802,595,303);burst(t-1.39,422,355,279,.3);burst(t-2.41,899,342,251)}
 else if(t>=19.833&&t<24.367||t>=37.3&&t<49.866){halo(663,429,206,'#ffdd8950');frame(663,429,1,.42,()=>path('M-36 -81 A90 90 0 1 0 66 61 A94 94 0 0 1 -36 -81',cream))}
 for(let i=0;i<23;i++){let x=(i*397)%1080,y=130+(i*713)%575,r=(2+sin(t*2+i*5)*2.5);if(r>0){line(x-r*1.7,y,x+r*1.7,y,cream,1.6);line(x,y-r*2,x,y+r*2,cream,1.6)}}
 for(let i=0;i<72;i++){let y=1265+i*6,x=525+sin(i*43)*250;line(x+sin(t*2+i)*38,y,x+sin(t*2+i)*38+45,y,'#ffe8978a',2)}
 })
}
function brand(){
 frame(95,178,.78,0,()=>{rect(-31,-31,62,62,'#9985ee',17);path('M-13 -18 H-2 C24 -18 24 18 -2 18 H-13 V-18 M-4 -10 V10 H-1 C11 10 11 -10 -1 -10 Z','#fff');dot(18,19,7.5,'#ee784e')})
 c.font='32px Strong';c.textAlign='left';c.fillStyle=cream;c.textBaseline='middle';c.fillText('Drack Bercerita',139,178)
}
function subtitle(t){
 let idx=caps.findLastIndex(g=>g[0].s-.04<=t);if(idx<0)return
 const g=caps[idx],duration=t-g[0].s+.04
 if(t>g.at(-1).e+.68&&idx!==caps.length-1)return
 c.save();c.translate(517,1432+18*(1-ease(duration*7)));c.globalAlpha=.95+.05*ease(duration*10)
 c.font='65px Strong';const wid=l=>c.measureText(l.map(w=>w.w).join(' ')).width
 let lines=[g]
 if(wid(g)>870){
 let best=1,loss=1e6;for(let k=1;k<g.length;k++){let d=Math.abs(wid(g.slice(0,k))-wid(g.slice(k)));if(d<loss){best=k;loss=d}}
 lines=[g.slice(0,best),g.slice(best)]
 }
 let space=c.measureText(' ').width
 lines.forEach((l,i)=>{let x=-wid(l)/2,y=80*(i-(lines.length-1)/2)
 for(let w of l){c.textAlign='left';c.textBaseline='middle';c.strokeStyle='#0d0e1bbf';c.lineJoin='round';c.lineWidth=9;c.strokeText(w.w,x,y);c.fillStyle=t>=w.s-.055&&t<=w.e+.035?gold:'#fffaf1';c.fillText(w.w,x,y);x+=c.measureText(w.w).width+space}
 });c.restore()
}
function scene(t,cover=false){
 let i=S.findLastIndex(s=>s<=t);i=Math.min(i,9);let u=t-S[i],p=clamp(u/(S[i+1]-S[i]))
 if(i===0||cover){sky(cover?1.04:t,1+p*.067,false,0,-p*40,true)}
 else if(i===1||i===9){sky(t,1.01+p*.11,i===9,0,-126);windowFrame(t);table(t)}
 else if(i===2||i===3){sky(t,1.28,0,0,15);rect(0,0,W,H,'#06072091');windowFrame(t);if(i===2)frame(527,866,.99+.105*p,-.04+.05*p,()=>clock(u));else frame(520,878,1+.045*sin(u),-.018*cos(u),()=>calendar(u))}
 else if(i===4||i===5||i===6){sky(t,i===4?1.28-.27*p:i===5?1+.09*p:1.4+.18*p,i===6,0,i===6?-95:-30);if(i===5)windowFrame(t)
 if(i===6){rect(0,0,W,H,'#1611244c');windowFrame(t);table(t)}}
 else if(i===7||i===8){sky(t,1.17+.06*p,i===8,0,-64);rect(0,0,W,H,i===7?'#070e2299':'#090f2866')
 if(i===7){
 let g=clamp((u-3.86)*3);for(let j=0;j<3;j++){let f=clamp((u-1.29-j*.64)*.91);if(f>0&&f<1){c.save();c.globalAlpha=1-f;dot(520,865,148+381*f,'#ffb85456');c.restore()}}
 halo(520,870,350,'#ffbe5c5c');txt(g>.5?'Ayahmu':'Ibumu',510,860,171,cream,'Poem',845)
 for(let j=0;j<3;j++)if(u>1.3+j*.64&&g<.5)dot(454+j*66,1050,13,gold)
 }else frame(521,844+25*sin(t),.97+.08*p,-.077+.097*p,()=>phone(t,u,u>2.9))}
 rect(0,0,W,390,grad(0,0,0,390,'#05091fb8','#05091f00'))
 rect(0,1136,W,784,grad(0,1136,0,1890,'#070c1e00','#070b20dd','#05091cf9'))
 for(let j=0;j<50;j++){let x=(213.41*j+sin(j*34+t*.46)*38+40)%1080,y=1670-((t*27+j*1231)%1260);dot(x,y,1.7+1.5*sin(j*54.8),'#ffe5a177')}
 brand()
 if(cover){rect(0,599,W,666,grad(0,599,0,1265,'#120c1b00','#0b1024ed','#10132844'));txt('TAHUN BARU',535,842,136,'#ffffff','Strong',928);txt('MENURUT',536,986,138,'#fff','Strong',914);txt('ISLAM',540,1148,203,'#fff','Strong',900);return}
 if(i===0){rect(0,604,W,516,grad(0,604,0,1120,'#0a0b1a00','#0c0b21db','#0c0b2100'));c.save();c.shadowColor='#091329';c.shadowBlur=24;txt('TAHUN BARU',518,802,123,'#fff','Strong',872);txt('menurut Islam',508,942,115,gold,'Poem',888);c.restore()}
 else if(i===1)txt('Setahun lalu…',522,421,65,cream,'Poem')
 else if(i===2)txt('31 DESEMBER',524,410,44,gold)
 else if(i===4){txt('Muhasabah',506,489,114,cream,'Poem');txt('MENILAI DIRI SENDIRI',518,611,37,gold)}
 else if(i===5){txt('QS. AL-HASYR',535,400,46,gold);txt('Ayat 18',527,478,65,cream,'Poem')}
 else if(i===7)txt('HR. BUKHARI 5971',521,425,44,gold)
 else if(i===9)txt('Untuk Ibu',520,423,76,cream,'Poem')
 subtitle(t)
 if(i>0&&u<.15)rect(0,0,W,H,'rgba(255,209,136,'+(.235*(1-u/.15))+')')
 if(t>S[10]-.26)rect(0,0,W,H,'rgba(0,4,17,'+clamp((t-S[10]+.26)/.26)+')')
}
if(process.argv[2]==='preview'){
 for(let t of [1,4,11,15,18,22,29,35,41,48,51]){scene(t);fs.writeFileSync('f'+t+'.jpg',canvas.toBuffer('image/jpeg',91))}
 scene(.01,true);fs.writeFileSync('Sampul.jpg',canvas.toBuffer('image/jpeg',95))
}else {
 async function render(){
 const total=Math.round(S.at(-1)*30)
 for(let f=0;f<total+18;f++){
 if(f<total)scene(f/30)
 else if(f===total)scene(.01,true)
 if(!process.stdout.write(Buffer.from(canvas.data())))await new Promise(r=>process.stdout.once('drain',r))
 }}
 render().catch(e=>{console.error(e);process.exitCode=1})
}
