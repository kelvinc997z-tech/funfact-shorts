from pathlib import Path
import json,subprocess
w=Path('../Waktu')
p=json.loads((w/'props.json').read_text())
k=p['id'];out=Path('public')/k;out.mkdir(exist_ok=True)
def ff(args):subprocess.run(['ffmpeg','-y','-loglevel','error',*map(str,args)],check=True)
r=p['duration']/299.6
ff(['-i',w/'audio.flac','-af',f'atempo={r},apad,atrim=duration=300,afade=t=out:st=298.8:d=1.2','-ar',48000,out/'audio.wav'])
p['duration']=300;p['segments'][-1]['endcard']=True
for s in p['timings']:
 for a in ['start','end']:s[a]/=r
 for word in s['words']:
  for a in ['s','e']:word[a]/=r
p['adegan']=[]
for i,s in enumerate(p['timings']):
 a=s['start'] if i else 0
 b=p['timings'][i+1]['start'] if i<28 else 300
 if i in (4,20,24,28):
  src,offset,credit={4:('jamluar',3,'NASA/JPL-Caltech'),20:('satelit',28,'NASA/JPL-Caltech  •  Ilustrasi orbit Sentinel-6'),24:('malam',26,'NASA  •  Bumi pada malam hari'),28:('malam',52,'NASA')}[i]
  ff(['-ss',offset,'-i',w/(src+'.mp4'),'-t',b-a+1,'-an','-vf',('crop=iw*0.80:ih*0.80:iw*0.1:ih*0.18,' if i==28 else '')+('setpts=2*PTS,' if i in (24,28) else '')+'scale=1920:1080,fps=30','-preset','veryfast','-crf','18',out/f'{i}.mp4'])
  p['adegan'].append(dict(a=a,b=b,jenis='klip',src=f'{k}/{i}.mp4',kredit=credit))
 else:p['adegan'].append(dict(a=a,b=b,jenis='grafis',grafis='Waktu',mode=str(i)))
(out/'props.json').write_text(json.dumps(p))
