import numpy as np,json,subprocess as sp,re
from scipy.io.wavfile import write
from scipy.signal import butter,sosfilt
sr=48000;S=[];start=0;parts=[];caps=[];timings=[]
for i in range(12):
 data=json.load(open(f'audio/{i}.json'));tx=''.join(data['characters']);a=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',f'audio/{i}.mp3','-ar','48000','-ac','1','-f','f32le','-']),dtype='<f4')
 # Retain years on screen. Start after the pause before the spoken clause.
 if i in (2,3):
  cut={2:3.405,3:2.61}[i]
  idx=tx.index(', ')+2
  tx=tx[idx].upper()+tx[idx+1:]
  for key in ['character_start_times_seconds','character_end_times_seconds']:
   data[key]=[v-cut for v in data[key][idx:]]
  a=a[round(cut*sr):]
 last=np.where(abs(a)>0.011)[0][-1]+int(.19*sr)
 a=a[:last]
 data['character_end_times_seconds']=[min(e,len(a)/sr) for e in data['character_end_times_seconds']]
 a=sosfilt(butter(2,75,fs=sr,btype='highpass',output='sos'),a)
 a=np.tanh(a*.128/np.std(a))*.9
 S.append(start);offset=start+.105;parts.append((offset,a))
 words=[dict(w=w[0],s=round(offset+data['character_start_times_seconds'][w.start()],3),e=round(offset+data['character_end_times_seconds'][w.end()-1],3)) for w in re.finditer(r'\S+',tx)]
 g=[]
 for word in words:
  if g and (len(g)>=4 or len(' '.join(v['w'] for v in g+[word]))>22 or g[-1]['w'].endswith('.')):
   caps.append(g);g=[]
  g.append(word)
 if g:caps.append(g)
 timings.append(dict(words=words))
 start=round((offset+len(a)/sr+.14)*30)/30
total=round(start+.44,3);S.append(total)
print(S);json.dump(dict(S=S,caps=caps,timings=timings),open("timeline.json","w"),ensure_ascii=False)
def fmt(t):
 n=round(t*1000);return f'00:{n//60000:02}:{n//1000%60:02},{n%1000:03}'
with open('Karachay.srt','w') as f:
 for i,g in enumerate(caps):
  end=min(caps[i+1][0]['s']-.01,g[-1]['e']+.24) if i+1<len(caps) else total-.18
  print(i+1,fmt(g[0]['s'])+' --> '+fmt(end),' '.join(x['w'] for x in g),'',file=f,sep='\n')
a=np.zeros((round(sr*total),2));rng=np.random.default_rng(7)
def add(t,y,p=0):
 j=round(t*sr);n=min(len(y),len(a)-j)
 if n>0:a[j:j+n]+=y[:n,None]*np.array([1-p,1+p])
for t,y in parts:add(t,y)
def sec(d):return np.arange(round(sr*d))/sr
def note(t,n,gain,d,p):
 x=sec(d);f=440*2**((n-69)/12)
 e=(1-np.exp(-x*75))*np.exp(-2.3*x)*np.minimum(1,(d-x)*4)
 y=sum(amp*np.sin(2*np.pi*f*k*x)*np.exp(-i*x) for i,(amp,k) in enumerate([(1,1),(.34,2.002),(.16,3.01),(.09,4.017)]))
 for k in range(3):add(t+k*.22,y*e*gain*.28**k,p*(-1)**k)
for i,t in enumerate(S[:-1]):
 for j,n in enumerate([[38,45,53],[34,41,50],[33,40,48],[36,43,52]][i%4]):
  d=S[i+1]-t+1;x=sec(d)
  add(t,.008*np.sin(np.pi*x/d)**1.5*np.sin(x*2*np.pi*(440*2**((n-69)/12)+.22*np.sin(x*2))),.3*(-1)**j)
 note(t+.22, [69,65,62,57][i%4],.021,3.6,.24)
 if i in [3,4,11]:continue
 x=sec(5);z=sosfilt(butter(2,[130,1350],fs=sr,btype='bandpass',output='sos'),rng.normal(size=len(x)))
 add(t,z/np.std(z)*(.023 if i==5 else .009)*np.sin(np.pi*x/5)**2,.17*(-1)**i)
for t in [S[0]+.21,S[7]+1.25,S[8]+1.5]:
 x=sec(2);add(t,.058*np.exp(-x*4)*np.sin(2*np.pi*(54*x+7*np.log1p(x*20))))
x=np.arange(len(a))/sr;a*=np.minimum(1,(total-x)/.5)[:,None]
write('mix.wav',sr,np.clip(a,-.98,.98).astype('f'))
