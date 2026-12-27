"""Rebuild only the opener from a verified previous episode and a timed voice take."""
import json,sys,subprocess as sp,shutil,math
from pathlib import Path as P
from PIL import Image,ImageDraw,ImageFont
from render_key import render_key

def run(*args):
    sp.run(['ffmpeg','-y','-v','error',*map(str,args)],check=True)

def title_card(text,path):
    im=Image.new('RGBA',(1080,1920))
    d=ImageDraw.Draw(im)
    for y in range(370,1540):
        alpha=max(0,min(1,(y-370)/285,(1540-y)/295))
        d.line((0,y,1080,y),fill=(15,11,10,int(255*alpha)))
    fontfile='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    for size in range(110,52,-2):
        f=ImageFont.truetype(fontfile,size)
        lines=['']
        for word in text.split():
            if f.getlength((lines[-1]+' '+word).strip())<=884:lines[-1]=(lines[-1]+' '+word).strip()
            else:lines.append(word)
        if len(lines)<=2 and all(lines):break
    assert len(lines)<=2 and all(f.getlength(x)<=884 for x in lines)
    d.text((514,770),'D R A C K   B E R C E R I T A',font=ImageFont.truetype(fontfile,30),fill='#e5bd89',anchor='mm')
    for j,line in enumerate(lines):
        d.text((514,969+(j-(len(lines)-1)/2)*size*1.14),line,font=f,fill='#fffaf2',anchor='mm')
    im.save(path)

def build(k):
    day,v,_=json.load(open('scripts/hookjobs.json'))[k]
    preview=k.startswith('drack-052-')
    c=json.load(open('docs/naskah/preview-052.json' if preview else f'content-drack/{k}.json'))
    root=P('ready')/k;root.mkdir(parents=True,exist_ok=True)
    old=P('old')/k
    p=json.load(open(old.with_suffix('.props.json')))
    assert p['id']==c['id']==k
    assert [s['say'] for s in p['segments'][1:]]==[s['say'] for s in c['segments'][1:]], k
    assert all(len(s.get('shots',[]))==len(s.get('shotFiles',[])) for s in p['segments'])
    w=json.load(open(f'voice/{k}.json'))
    assert ''.join(x['w'] for x in w).split()==[''.join(c['segments'][0]['say'].split())]
    cut=round((p['timings'][1]['start']-.09)*30)/30
    end=math.ceil((w[-1]['e']+.26)*30)/30
    offset=end-cut
    assert 1<end<9 and cut>1
    card=root/'card.png';title_card(c['hook'],card)
    # Use the original moving shot after its initial fade. Cover the baked title, keep footage and all remaining speech.
    start=min(.82,cut*.42);span=max(.35,cut-start-.5)
    filt=f"""[0:v]trim=start={start}:duration={span},setpts=(PTS-STARTPTS)*{end/span},fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame={round(end*30)},setsar=1[scene];
[scene][1:v]overlay=0:0:eof_action=repeat[front];
[0:v]trim=start_frame={round(cut*30)},setpts=PTS-STARTPTS,setsar=1[tail];
[front][tail]concat=n=2:v=1:a=0[v];
[2:a]loudnorm=I=-16:TP=-2:LRA=9,aresample=48000,aformat=channel_layouts=stereo,adelay=65:all=1,apad,atrim=duration={end},afade=t=out:st={end-.1}:d=0.1[intro];
[0:a]atrim=start={cut},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.04[body];
[intro][body]concat=n=2:v=0:a=1[a]"""
    base=root/k
    movie=base.with_suffix('.mp4')
    run('-i',old.with_suffix('.mp4'),'-i',card,'-i',f'voice/{k}.wav','-filter_complex',filt,'-map','[v]','-map','[a]','-r',30,'-c:v','libx264','-threads',3,'-preset','veryfast','-crf',18,'-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',movie)
    card.unlink()
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',movie]))
    video,audio=info['streams'][:2]
    dur=float(video['duration'])
    assert (video['width'],video['height'])==(1080,1920) and abs(dur-float(audio['duration']))<.2 and dur<180
    for t in p['timings'][1:]:
        for x in [t,*t['words']]:
            for field in ('start','end','s','e'):
                if field in x:x[field]=round(x[field]+offset,4)
    for x in w:
        x['s']+=.065;x['e']+=.065
    p['timings'][0]=dict(start=.065,end=w[-1]['e'],words=w)
    assert p['timings'][0]['end']<p['timings'][1]['start'] and p['timings'][-1]['end']<dur+.1
    p['segments'][0].update(c['segments'][0]);p.update(hook=c['hook'],duration=dur)
    if p.get('teaser'):
        for field in ['from','to']:p['teaser'][field]+=offset
    base.with_suffix('.props.json').write_text(json.dumps(p,ensure_ascii=False))
    base.with_suffix('.render-key').write_text(render_key(c))
    shutil.copyfile(old.with_suffix('.jpg'),base.with_suffix('.jpg'))
    if v!='-':
        base.with_suffix('.experiment-tag').write_text('drack-hook-14d:'+v+'\n')
        base.with_suffix('.experiment.json').write_text(json.dumps(c,ensure_ascii=False))
    P('qa').mkdir(exist_ok=True)
    for j,t in enumerate([.1,end-.24,end+.5]):
        run('-ss',t,'-i',movie,'-frames:v',1,'-vf','scale=180:320',f'qa/{k}-{j}.jpg')
    print(k,day,v,round(end,2),dur,flush=True)

if __name__=='__main__':build(sys.argv[1])
