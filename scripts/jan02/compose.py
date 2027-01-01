from world import *
from PIL import ImageChops
import subprocess
from bisect import bisect_right
assert W==1080
def gradients():
 y,x=np.ogrid[0:H,0:W]
 alpha=np.clip(.56*np.maximum(0,1-y/406)+.17*((x-W/2)/(W/2))**2+.84*np.clip((y-1110)/383,0,1),0,.98)
 m=Image.new('RGBA',(W,H),'#060a1b');m.putalpha(Image.fromarray((alpha*255).astype('uint8')));d=ImageDraw.Draw(m)
 d.rounded_rectangle((66,149,120,203),14,'#20786e')
 d.text((92,174),'K',font=font(35),anchor='mm',fill='white');d.ellipse((102,186,113,197),'#ff9558')
 d.text((140,175),'Kokoh Klepon',font=font(32),anchor='lm',fill='#fff6ec',stroke_width=1,stroke_fill='#171530')
 return m
matte=gradients()
titles=['DANAU DITIMBUN','KARACHAY','MAYAK  •  SEJAK 1951','MUSIM KERING  •  1967','DASAR DANAU','DEBU RADIOAKTIF','MENCEGAH DEBU','BETON BERONGGA','LAPISAN BATU','SELESAI  •  2015','SUMUR PANTAU','AIR TANAH']
@lru_cache(maxsize=16)
def header(i):
 im=Image.new('RGBA',(1080,650));d=ImageDraw.Draw(im)
 def label(x,y,s,n,f='b',color='fff8df',stroke=4):
  d.text((x,y),s,fill='#'+color,stroke_width=stroke,stroke_fill='#0b1329bc',font=font(n,f),anchor='mm')
 label(513,346,titles[i],66 if i==0 else 53,'b','ffdb8a')
 if i in [0,1,11]:label(513,436,{0:'Blok beton?',1:'Ural, Rusia',11:'Tulis dugaanmu'}[i],64,'i')
 return im
@lru_cache(maxsize=12)
def sub(idx,k):
 g=caps[idx];im=Image.new('RGBA',(W,261));d=ImageDraw.Draw(im);f=font(59)
 width=lambda l:sum(f.getlength(w['w'])+f.getlength(' ') for w in l)-f.getlength(' ')
 lines=[g]
 if width(g)>868:
  q=min(range(1,len(g)),key=lambda j:abs(width(g[:j])-width(g[j:])))
  lines=[g[:q],g[q:]]
 n=0
 for j,line in enumerate(lines):
  x=517-width(line)/2;y=130+(j-(len(lines)-1)/2)*84
  for w in line:
   d.text((int(x),int(y)),w['w'],font=f,anchor='lm',fill='#ffcf70' if k==n else '#fffaf3',stroke_width=5,stroke_fill='#080c20ef');n+=1;x+=f.getlength(w['w'])+f.getlength(' ')
 return im
def decorate(t,cover=False):
 im=render(t)
 # optical diffusion on bright highlights
 glow=im.resize((180,320),Image.Resampling.BILINEAR).point([int(max(0,j-112)*.46) for j in range(256)]*3).filter(ImageFilter.GaussianBlur(4)).resize(im.size,Image.Resampling.BILINEAR)
 im=ImageChops.screen(im,glow)
 im.paste(matte,mask=matte)
 if cover:
  d=ImageDraw.Draw(im,'RGBA')
  for y in range(1920):
   k=min(1,max(0,1-abs(y-923)/464))
   if k:d.line((0,y,1080,y),fill=(7,10,27,int(211*k)))
  for word,y,s in [('DANAU',735,135),('DITIMBUN',902,140),('BETON?',1096,169)]:
   d.text((540,y),word,anchor='mm',fill='white',font=font(s),stroke_width=5,stroke_fill='#0c1123c0')
  return im
 i=bisect_right(S,t)-1;u=t-S[i]
 title=header(i)
 im.paste(title,(0,int(-46*(1-smooth(u/.47)))),title)
 idx=bisect_right([g[0]['s']-.05 for g in caps],t)-1
 if idx>=0:
  g=caps[idx];k=bisect_right([w['s']-.04 for w in g],t)-1
  if k>=0 and t>g[-1]['e']+.11:k=-1
  subim=sub(idx,k);im.paste(subim,(0,1293+int(15*(1-smooth((t-g[0]['s']+.04)/.14)))),subim)
 if u<.17 and i>0:im=Image.blend(im,Image.new('RGB',im.size,'#ffdeb0'),.23*(1-u/.17)**2)
 if t>S[-1]-.28:im=Image.blend(im,Image.new('RGB',im.size,'#070c1b'),smooth((t-S[-1]+.28)/.28))
 return im
if __name__=='__main__':
 if sys.argv[1]=='test':
  ts=time.time()
  sheet=Image.new('RGB',(864,1152))
  for i,t in enumerate(S[:-1]):
   im=decorate(t+(S[i+1]-t)*.55);sheet.paste(im.resize((216,384)),(216*(i%4),384*(i//4)))
  sheet.save('../../../jan02-work/lake.jpg',quality=94)
  print(time.time()-ts)
 else:
  cover=decorate(S[0]+.34,True);cover.save('Sampul.jpg',quality=96)
  part=int(sys.argv[2]);total=round(S[-1]*30)
  for j in range(part*total//4,(part+1)*total//4):
   f=decorate(j/30);sys.stdout.buffer.write(f.tobytes())
   if j%150==0:print(j,file=sys.stderr,flush=True)
  for j in range(8 if part==3 else 0):sys.stdout.buffer.write(cover.tobytes())
