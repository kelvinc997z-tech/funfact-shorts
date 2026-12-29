import sys,json,subprocess,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from scipy.io.wavfile import write
import numpy as np
sys.path.insert(0,str(Path.cwd()/"scripts"))
from make_audio import _eleven,SR
p=Path("out");p.mkdir(exist_ok=True)
rows=[
("BISA TEBAK?","PROGRAM INI BERHENTI?","Bisakah A I selalu menebak kapan sebuah program berhenti? Coba lihat dua contoh ini."),
("PROGRAM SATU","1  2  3  4  5  →  SELESAI","Program pertama menghitung sampai lima, lalu selesai."),
("PROGRAM DUA","1  2  3  4  5  →  …","Program kedua terus menambah satu. Menunggu lebih lama cuma membuktikan ia belum berhenti."),
("BALIK PREDIKSINYA","BERHENTI  ↔  MENGULANG","Sekarang buat program yang selalu melakukan kebalikan dari tebakan mesin tentang dirinya. Kalau ditebak berhenti, ia mengulang. Kalau ditebak mengulang, ia berhenti."),
("BATAS KOMPUTASI","PREDIKSI BISA DIBANTAH","Dua jawaban itu sama-sama salah untuk program pembalik tadi. Itulah masalah penghentian. Lihat video terkait untuk penjelasan lengkap di Kokoh Klepon.")]
voice={"id":"DxHSoSfqjcPfPbzWJ8Va","speed":1.04,"stability":.5,"style":.3}
def ff(*a): subprocess.run(["ffmpeg","-v","error","-y",*a],check=True)
def font(n):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",n)
for i,(label,headline,narration) in enumerate(rows):
    y,words=_eleven(narration,voice=voice)
    assert len(words)>6
    y=np.pad(y,(int(.12*SR),int((.45 if i<4 else 1)*SR)))
    n=math.ceil(len(y)*30/SR)
    a=p/f"{i}.wav";write(a,SR,y)
    im=Image.new("RGB",(720,1280),"#091B23");d=ImageDraw.Draw(im)
    d.rounded_rectangle((46,346,674,855),25,fill="#102932",outline="#396669",width=3)
    for x in range(76,660,43):
        for yy in range(370,850,43): d.point((x,yy),fill="#52787B")
    d.text((55,154),"KOKOH KLEPON",font=font(26),fill="#87F5CE")
    d.text((55,217),label,font=font(35),fill="#B7CED0")
    z=53
    while d.textlength(headline,font=font(z))>590:z-=1
    d.text((360,584),headline,font=font(z),fill="#FFCB72",anchor="mm")
    if i==4:d.text((360,737),"BUKA VIDEO TERKAIT ↓",font=font(31),fill="#87F5CE",anchor="mm")
    d.text((55,1071),"MASALAH PENGHENTIAN",font=font(22),fill="#87F5CE")
    d.line((55,1124,665,1124),fill="#345458",width=3)
    d.line((55,1124,55+122*(i+1),1124),fill="#87F5CE",width=4)
    pic=p/f"{i}.png";im.save(pic)
    def stamp(t):
        ms=round(1000*(t+.12));m,s=divmod(ms//1000,60)
        return f"00:{m:02}:{s:02},{ms%1000:03}"
    lines=[]
    for k in range(0,len(words),5):
        batch=words[k:k+5]
        lines.append(f"{len(lines)+1}\n{stamp(batch[0]['s'])} --> {stamp(batch[-1]['e'])}\n"+' '.join(x['w'] for x in batch))
    sub=p/f"{i}.srt";sub.write_text("\n\n".join(lines)+"\n")
    ff("-loop","1","-framerate","30","-i",str(pic),"-i",str(a),"-vf",f"subtitles={sub}:force_style='FontSize=15,Alignment=2,MarginV=60,BorderStyle=3,Outline=2'","-af","apad","-t",f"{n/30:.6f}","-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p","-c:a","aac",str(p/f"{i}.mp4"))
    print("Rendered scene",i+1,flush=True)
(p/"concat").write_text("".join(f"file '{i}.mp4'\n" for i in range(len(rows))))
ff("-f","concat","-safe","1","-i",str(p/"concat"),"-af","loudnorm=I=-15:TP=-2:LRA=8","-c:v","copy","-c:a","aac","-ar","48000","-movflags","+faststart",str(p/"batas-ai-short.mp4"))
