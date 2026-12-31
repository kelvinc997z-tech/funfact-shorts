from pathlib import Path
import json,subprocess as sp
vid='2027-01-01-mercusuar-flannan'
p=Path('deliver')/vid
t=json.load(open('timeline.json'))
sc=json.load(open(f'{p}.experiment.json'))
assert open(f'{p}.experiment-tag').read().strip()=='drack-hook-14d:B'
assert sc['segments'][0]['say']=='Ke mana tiga penjaga mercusuar Flannan?'
assert len(t['timings'])==len(sc['segments'])==12
for i,(seg,tm) in enumerate(zip(sc['segments'],t['timings'])):
 assert ' '.join(w['w'] for w in tm['words'])==seg['say'],i
 f=f'{p}.scene-{i:02d}.jpg'
 sp.run(['ffmpeg','-loglevel','error','-ss',str((t['S'][i]+t['S'][i+1])/2),'-i',str(p)+'.mp4','-frames:v','1','-vf','scale=360:640',f],check=True)
 seg['shotFiles']=[Path(f).name]
t.update(segments=sc['segments'],experiment_id='drack-hook-14d',experiment_variant='B',voice='ElevenLabs Vik',source='https://www.nlb.org.uk/history/flannan-isles/')
json.dump(t,open(f'{p}.props.json','w'),ensure_ascii=False)
