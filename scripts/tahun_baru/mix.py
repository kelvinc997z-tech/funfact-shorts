import numpy as np,json,subprocess as sp,re
from scipy.io.wavfile import write
from scipy.signal import butter,sosfilt
sr=48000;S=[];start=0;parts=[];caps=[];timings=[]
groups=[
[3,4],[4,3,5],[2,3,3],[3,3,3,4],[4,5],[4,3,3,4,4],[2,3,4],[3,3,3],[3,3,3,3,4],[3,3]]
for i,g in enumerate(groups):
 data=json.load(open(f'audio/{i}.json'));tx=''.join(data['characters']);a=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',f'audio/{i}.mp3','-ar','48000','-ac','1','-f','f32le','-']),dtype='<f4')
 a=sosfilt(butter(2,75,fs=sr,btype='highpass',output='sos'),a)
 a=np.tanh(a*.128/np.std(a))*.9
 S.append(start);offset=start+.105;parts.append((offset,a))
 words=[dict(w=w[0],s=round(offset+data['character_start_times_seconds'][w.start()],3),e=round(offset+data['character_end_times_seconds'][w.end()-1],3)) for w in re.finditer(r'\S+',tx)]
 print(i,len(words),sum(g),tx)
 if i==1:words[4]['w']='“Bu,';words[-1]['w']+='”'
 if i==5:words[2]['w']='Al-Hasyr';words[3]['w']=''
 if i==7:words[2]['w']='“Ibumu.”'
 if i==9:words[0]['w']='“Bu,';words[-1]['w']+='”'
 if len(words)!=sum(g):g[-1]+=len(words)-sum(g)
 k=0
 for l in g:
  group=words[k:k+l];k+=l
  if not group:continue
  if not group[-1]['w']:group[-2]['e']=group[-1]['e']
  group=[w for w in group if w['w']]
  caps.append(group);timings.append(dict(words=group))
 start=round((offset+len(a)/sr+(.5 if i in [6,8] else .19))*30)/30
total=round(start+1.2,3);S.append(total)
print(S);json.dump(dict(S=S,caps=caps,timings=timings),open("timeline.json","w"),ensure_ascii=False)
def fmt(t):
 n=round(t*1000);return f'00:{n//60000:02}:{n//1000%60:02},{n%1000:03}'
with open('Tahun-Baru.srt','w') as f:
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
for i,ts in enumerate(np.arange(0,total-2,4.5)):
 chord=[[45,52,60,64,71],[41,48,57,60,67],[48,55,59,64,72],[43,50,57,62,67]][i%4]
 for j,n in enumerate(chord):
  x=sec(6.2);f=440*2**((n-69)/12);env=np.sin(np.pi*x/6.2)**1.5
  add(ts,.0048*env*(np.sin(2*np.pi*x*f)+np.sin(2*np.pi*x*(f+.37))),.38*(-1)**j)
 for k,j in enumerate([0,2,3,4,3]):
  note(ts+[0,.53,1.14,2.25,3.4][k],chord[j]+(12 if j==0 else 0),.022 if k==0 else .014,3.1,(-1)**k*.32)
for t in np.arange(S[2],S[3],1):
 x=sec(.095);add(t,.04*np.exp(-x*52)*np.sin(x*7900),-.18)
for t in [.12,1.16,2.11,S[3]+2.8]:
 x=sec(1.25);z=sosfilt(butter(2,[80,600],fs=sr,btype='bandpass',output='sos'),rng.normal(size=len(x)))
 add(t,z/np.std(z)*.014*np.exp(-x*4)*(1-np.exp(-x*31)))
note(S[8]+2.3,76,.023,1.5,-.2);note(S[8]+2.55,79,.027,2,.2)
x=np.arange(len(a))/sr;a*=np.minimum(1,(total-x)/1.2)[:,None]
write('mix.wav',sr,np.clip(a,-.98,.98).astype('f'))
