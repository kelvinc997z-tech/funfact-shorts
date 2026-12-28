from pathlib import Path
import json, subprocess, sys, math
import numpy as np
from scipy.io.wavfile import write
sys.path.insert(0,str(Path.cwd() / "scripts"))
from make_audio import _eleven, SR
p=Path(__file__).parent
out=Path("out")
out.mkdir(exist_ok=True)
id=p.name
phrases=[r[3] for r in json.loads((p/"naskah.json").read_text())]
voice={"id":"DxHSoSfqjcPfPbzWJ8Va","speed":0.98,"stability":0.5,"style":0.3}
timeline=[]
chapters=[]
offset=0.0
def run(*a):
    subprocess.run(a,check=True)
for i,line in enumerate(phrases):
    chapters.append(offset)
    y,words=_eleven(line,phrases[i-1] if i else "",phrases[i+1] if i+1<len(phrases) else "",voice)
    assert len(words)>8 and len(y)>5*SR
    track=np.pad(y,(int(.25*SR),int(.48*SR)))
    frames=math.ceil(len(track)*30/SR)
    wav=out/f"audio-{i:02}.wav"
    write(wav,SR,track)
    timeline.append({"words":[{"w":w["w"],"s":offset+.25+w["s"],"e":offset+.25+w["e"]} for w in words]})
    run("ffmpeg","-v","error","-y","-loop","1","-framerate","30","-i",str(p/f"slide-{i:02}.png"),"-i",str(wav),"-af","apad","-t",f"{frames/30:.6f}","-c:v","libx264","-threads","3","-preset","ultrafast","-pix_fmt","yuv420p","-c:a","aac",str(out/f"clip-{i:02}.mp4"))
    offset+=frames/30
    print(f"Bab {i+1}: {offset:.2f}s",flush=True)
props=out/f"{id}.props.json"
props.write_text(json.dumps({"timings":timeline,"chapters":chapters},ensure_ascii=False))
from upload_short import srt_from_props
srt=out/"narration.srt"
srt.write_text(srt_from_props(props))
source=out/"join.txt"
source.write_text("".join(f"file 'clip-{i:02}.mp4'\n" for i in range(len(phrases))))
run("ffmpeg","-v","error","-y","-f","concat","-safe","1","-i",str(source),"-vf",f"subtitles={srt}:force_style='FontName=DejaVu Sans,FontSize=16,BorderStyle=3,Outline=3,MarginV=15'","-af","loudnorm=I=-16:TP=-1.5:LRA=9","-c:v","libx264","-threads","4","-preset","fast","-crf","19","-c:a","aac","-ar","48000","-movflags","+faststart",str(out/f"{id}.mp4"))
