from PIL import Image,ImageDraw,ImageFont
import numpy as np,math,random,json,sys,subprocess,functools
from pathlib import Path
D=Path('../Cahaya');K='kokoh-long-005-cahaya'; P=Path('public')/K;P.mkdir(exist_ok=True)
F=functools.lru_cache(None)(lambda s:ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf',s))
G='#81f6d6';Y='#ffcb72';W='#f5faff';B='#04141a'
random.seed(5);rng=np.random.default_rng(5)
y,x=np.mgrid[:720,:1280];v=np.exp(-((y-350)/210)**2-((x-640)/520)**2)
sky=Image.fromarray(np.uint8(np.stack([4+v*5,16+v*31,24+v*36],-1)))
d=ImageDraw.Draw(sky)
for _ in range(950):
 a=random.randrange(1280);b=random.randrange(720);l=random.randrange(30,135);d.point((a,b),(l,l+20,l+24))
@functools.lru_cache(None)
def planet(k,r):
 n=round(2.7*r);y,x=(np.mgrid[:n,:n]-n/2)/r;u=np.hypot(x,y);z=np.sqrt(np.maximum(0,1-u*u))
 q=sum(np.asarray(Image.fromarray(rng.normal(size=(j,j)).astype('f')).resize((n,n),3))*w for j,w in [(8,.7),(20,.38),(55,.23),(120,.2),(340,.16)])
 if k in 'sp':
  rgb=np.array([255,152,40] if k=='s' else [255,75,33])
  a=1+.3*z+q*.23+rng.normal(size=u.shape)*.12
  c=a[...,None]*rgb+[50,0,0];c+=np.exp(-((u-.98)/.033)**2)[...,None]*[80,90,40]
 else:
  rgb={'e':[23,124,203],'m':[235,96,50],'l':[181,193,201],'b':[9,20,32]}[k]
  c=(1+q*.24)[...,None]*rgb
  if k=='e':
   c[q>.28]=[66,177,131];c+=np.maximum(0,q+.35*np.sin(23*y)-.5)[...,None]*108
  c*=np.clip(.22+.66*z-.68*x-.24*y,.10,1)[...,None]
  c+=np.exp(-((u-.98)/.04)**2)[...,None]*[38,85,98]
 c[u>1]=[255,100,12] if k in 'sp' else [45,154,230]
 return Image.fromarray(np.uint8(np.clip(np.dstack([c,255*np.exp(-np.maximum(u-1,0)*(12 if k in 'sp' else 31))]),0,255)))
def ball(k,x,y,r):
 a=planet(k,r);im.paste(a,(round(x-a.width/2),round(y-a.height/2)),a)
im=sky.copy();ball('s',678,360,304);ball('b',515,372,271);im.crop((280,0,1000,720)).save(P/'img_0_0.jpg',quality=96)
if 'thumb' in sys.argv:quit()
c=json.load(open('content-kokoh-long/'+K+'.json'));p=json.load(open(D/'props.json'));times=p['timings']
rate=p['duration']/599.7
print('tempo',rate,flush=True)
chap=[];subs=[];srt=[]
def stamp(t):
 m,s=divmod(round(t*1000),60000);return f'00:{m:02}:{s//1000:02},{s%1000:03}'
for i,t in enumerate(times):
 for k in ['start','end']:t[k]/=rate
 if 'bab' in c['segments'][i]:
  m,s=divmod(int(t['start']) if i else 0,60);chap.append(f"{m:02}:{s:02} "+c['segments'][i]['bab'])
 t['chapter']=chap[-1][6:];t['no']=len(chap)
 for w in t['words']:
  for k in ['s','e']:w[k]/=rate
 words=t['words']
 for j in range(0,len(words),6):
  a=words[j:j+6];s=a[0]['s'];e=a[-1]['e'];txt=' '.join(z['w'] for z in a);subs.append((s,e,txt));srt.append(f'{len(subs)}\n{stamp(s)} --> {stamp(e)}\n{txt}\n')
(P/'props.json').write_text(json.dumps({'timings':times}));(D/'Indonesia.srt').write_text('\n'.join(srt));(D/'bab').write_text('\n'.join(chap))
logo=Image.open(D/'Sampul.jpg').crop((54,618,173,677))
labels='Kapan bayanganmu hilang?|12.01   →   12.05|Sekitar 12.08.20|Eksperimen pikiran|3 meter|10 nanodetik|1 nanodetik  ≈  30 cm|Hampir 300.000 km per detik|7½ keliling Bumi|Cermin di Bulan|Apollo 11   /   1969|Pulsa laser|384.400 km|2,56 detik?|Jarak  =  kecepatan × waktu ÷ 2|Menjauh 3,8 cm per tahun|Berapa lama lagi?|150.000.000 km  ÷  300.000 km/s|150.000  ÷  300  =  500 detik|8 menit  +  20 detik|Satu arah|Cahaya masih dalam perjalanan|Jangan menatap Matahari|Bahaya di depan|Contoh jarak   /   180 juta km|Gelombang radio|600 detik  =  10 menit|Gambar yang terlambat|13.00   →   13.10|13.10   →   13.20|13.20   →   13.30|Navigasi mandiri|Jarak terus berubah|Proxima Centauri|4,2 tahun cahaya|Usia 10   →   14,2 tahun|Balasan tiba di usia 18,4 tahun|Lebih dari 4 tahun lalu|Andromeda   /   2,5 juta tahun lalu|Dua lampu|Bersamaan pukul 09.00|Dekat   /   08.59|Jauh   /   08.57|Tiba bersamaan|Album masa lalu|Kamu pilih yang mana?'.split('|')
@functools.lru_cache(1024)
def lettering(s,n,col):
 f=F(n);a=Image.new('RGBA',(int(f.getlength(s))+10,n*2));ImageDraw.Draw(a).text((5,n),s,font=f,anchor='lm',fill=col);return a
def text(x,y,s,n=26,col=W):
 a=lettering(s,n,col);im.paste(a,(int(x-a.width/2),int(y-n)),a)
def dot(x,y,r,col):d.ellipse((x-r,y-r,x+r,y+r),fill=col)
def ray(x,x2,y,u,col=Y):
 d.line((x,y,x2,y),fill='#446774',width=2);a=x+(x2-x)*u
 d.line((x,y,a,y),fill=col,width=4);dot(a,y,10,col);dot(a,y,5,W)
def frame(t):
 global im,d
 i=max([0]+[j for j,h in enumerate(times) if h['start']<=t]);h=times[i];dt=max(0,t-h['start']);u=min(1,dt/max(1,h['end']-h['start']));v=(1-math.cos(u*math.pi))/2
 im=sky.copy();d=ImageDraw.Draw(im);y=353;dy=round(7*math.sin(t))
 if t>times[-1]['end']-2.6:
  im.paste(logo.resize((310,154)),(485,176));text(640,396,'Kokoh Klepon',67);text(640,480,c['endcard']['sub'],29,G);return im
 text(110,54,'0'+str(h['no'])+' / 07',20,G);text(640,54,h['chapter'].upper(),20,G)
 im.paste(logo,(1104,26))
 text(640,141+15*max(0,1-dt*2),labels[i],46 if len(labels[i])<26 else 38)
 if 4<=i<=6:
  d.rounded_rectangle((136,310,287,386),14,fill='#29687b');d.polygon([(254,308),(329,283),(329,413),(254,388)],fill='#6396ab');d.rectangle((329,285,340,410),fill=Y)
  d.rectangle((1060,247,1080,459),fill=W)
  n=1 if i==6 else 10
  for j in range(n+1):
   a=340+720*j/n;d.line((a,427,a,456),fill=G,width=3)
  ray(340,1060,348,min(1,(dt/4%1)*1.4));text(700,497,'30 cm' if i==6 else '3 m',32,G)
 elif i in (7,8,32):
  if i==32:
   ball('s',640,y,52)
   for r,k,speed in [(275,'e',1.6),(450,'m',.84)]:
    d.ellipse((640-r,y-r*.39,640+r,y+r*.39),outline='#54838b',width=2);ball(k,640+r*math.cos(speed*v*4),y+r*.39*math.sin(speed*v*4),37)
  else:
   ball('e',640,y,137);a=-90+2700*v
   d.arc((471,184,809,522),-90,a,fill=Y,width=4);dot(640+169*math.cos(math.radians(a)),y+169*math.sin(math.radians(a)),10,W)
   text(297,y,'40.000 km',32,G);text(983,y,f'{7.5*v:.1f} ×'.replace('.',','),46,Y)
 elif i in (9,10):
  ball('l',319,y,166);d.rounded_rectangle((700,250,1030,454),18,fill='#1a4555',outline=W,width=3)
  for j in range(32):
   a=729+j%8*39;b=285+j//8*44;dot(a,b,16,G if (j%8)==int(t*3)%8 else '#80a1af');dot(a,b,11,B)
  text(865,499,'Reflektor laser',27,G)
 elif i in (23,31):
  d.polygon([(0,458),(258,415),(660,457),(1079,399),(1280,433),(1280,579),(0,579)],fill='#803a2a')
  a=230+380*v
  for j in [-70,0,70]:
   dot(a+j,431,32,B);dot(a+j,431,20,'#839aaa');d.line((a+j,431,a,369),fill=W,width=6)
  d.rounded_rectangle((a-107,331,a+104,382),8,fill='#e6bb7e');d.line((a+59,339,a+59,251),fill=W,width=10);d.rectangle((a+27,248,a+101,284),fill=W);dot(a+86,265,13,B)
  d.polygon([(797,446),(871,340),(969,368),(1040,444)],fill='#b65b3f')
  if i==31:d.line((a+106,430,783,509,1070,509,1210,441),fill=G,width=6)
  else:d.line((a+105,267,866,340),fill=Y,width=3)
 elif 39<=i<=43:
  for j in range(2):
   a=[775,215][j];b=287+156*j;dot(a,b,25,Y);text(a,b-60,['1 menit cahaya','3 menit cahaya'][j],23,Y);ray(a,1055,b,max(0,(v*3-2) if not j else v))
  d.line((1055,234,1055,486),fill=G,width=5);text(1119,358,'09.00',25,G)
 elif i==38:
  for j in range(1500):
   r=math.sqrt(j/1500)*423;a=r*.017+j%2*math.pi+math.sin(j*71)*.36+v*.33;xx=r*math.cos(a);yy=.28*r*math.sin(a)
   dot(640+xx,y+yy-.25*xx,1+j%3,Y if j<240 else ['#77a0ac','#b0c7df','#3b6675'][j%3])
  dot(640,y,26,Y);dot(640,y,17,W)
 else:
  k='l' if 11<=i<=15 else 'm' if 24<=i<=30 else 'p' if 33<=i<=37 else 's'
  a,b=((235,1045) if k=='s' else (1045,235));b+=int((1 if b>640 else -1)*40*v)
  forward=i not in (11,24,29,33,34,35)
  if i in (11,13,14,36):forward=v>.5;v=abs(v*2-1) if forward else v*2
  if i in (0,1,2,21):
   ball('s' if i==0 and dt<1.5 else 'b',a,y,127)
   for j in range(12):
    x=a+138+j*48+550*((i+v)/3 if i<3 else v)
    if x<b-90:dot(x,y,7,Y)
  else:
   ray(a if forward else b,b if forward else a,y,v,G if not forward else Y);ball(k,a,y,125 if k=='s' else 96)
  ball('e',b,y+dy,90)
  text(a,521,dict(l='Bulan',s='Matahari',m='Mars',p='Proxima')[k],27,Y);text(b,521,'Bumi',27,G)
  if i in (12,13,14,26,27,28,29,30,35,36,37):text(640,295,'1,28 detik' if k=='l' else '10 menit' if k=='m' else '4,2 tahun',32,G)
  if i==15:text(640,287,'+ 3,8 cm',34,G)
 d.rectangle((0,580,1280,720),fill=B)
 for s,e,txt in subs:
  if s<=t<=e:
   text(640,641,txt,min(35,int(1850/max(1,len(txt)))));break
 d.rectangle((0,714,t/600*1280,720),fill=G)
 return im
if 'check' in sys.argv:
 a=Image.new('RGB',(1200,12*169))
 for j,h in enumerate(times):a.paste(frame(h['start']+4).resize((300,169)),(j%4*300,j//4*169))
 a.save(D/'sheet.jpg');quit()
subprocess.run(['ffmpeg','-y','-v','error','-i',D/'audio.flac','-af',f'atempo={rate},apad,atrim=duration=600,afade=t=out:st=598.9:d=1.1',D/'mix.wav'],check=True)
proc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','15','-i','-','-i',D/'mix.wav','-vf','scale=1920:1080,fps=30,format=yuv420p','-c:v','libx264','-preset','veryfast','-threads','4','-crf','21','-c:a','aac','-b:a','192k','-movflags','faststart',D/'Cahaya.mp4'],stdin=subprocess.PIPE)
for j in range(9000):proc.stdin.write(frame(j/15).tobytes())
proc.stdin.close();sys.exit(proc.wait())
