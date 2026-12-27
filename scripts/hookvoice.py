import json,os,urllib.request,pathlib,time
from make_audio import eleven,wav,SR
P=pathlib.Path
p=P('voice');p.mkdir(exist_ok=True)
jobs=json.load(open('scripts/hookjobs.json'))
cs={i:json.load(open('docs/naskah/preview-052.json' if i.startswith('drack-052-') else 'content-drack/'+i+'.json')) for i in jobs}
r=json.load(urllib.request.urlopen(urllib.request.Request('https://api.elevenlabs.io/v1/user/subscription',headers={'xi-api-key':os.environ['ELEVEN_API_KEY']})))
need=sum(len(c['segments'][0]['say']) for c in cs.values())
assert r['character_limit']-r['character_count']>need+150
print('Characters',need)
for i,c in cs.items():
 a,b=c['segments'][:2]
 y,words=eleven(a['say'],'',b['say'],c['cast'][a['speaker']]['voice'])
 wav.write(p/(i+'.wav'),SR,y)
 (p/(i+'.json')).write_text(json.dumps(words))
 print(i,len(y)/SR,flush=True)
 time.sleep(.4)
