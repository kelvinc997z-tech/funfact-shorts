import json,os,base64,urllib.request,urllib.error
from pathlib import Path
def api(route,body=None):
    req=urllib.request.Request("https://api.elevenlabs.io/v1/"+route,headers={"Content-Type":"application/json","xi-api-key":os.environ['ELEVEN_API_KEY']},data=None if body is None else json.dumps(body).encode())
    try:
        with urllib.request.urlopen(req,timeout=110) as r:return json.load(r)
    except urllib.error.HTTPError as e: raise SystemExit("ElevenLabs HTTP "+str(e.code))
texts=json.loads(Path(__file__).with_name('narasi.json').read_text())
q=api("user/subscription")

text='\n\n'.join(texts)
if q.get('can_extend_character_limit')!=False:raise SystemExit('Automatic overage not disabled')
if q['character_limit']-q['character_count'] < len(text)*.5+25:raise SystemExit('Not enough included credits for Flash')
out=Path("vik");out.mkdir()
r=api("text-to-speech/DxHSoSfqjcPfPbzWJ8Va/with-timestamps?output_format=mp3_44100_128",{"text":text,"model_id":"eleven_flash_v2_5","language_code":"id","voice_settings":{"stability":.52,"similarity_boost":.80,"speed":.93,"use_speaker_boost":True}})
(out/'vik.mp3').write_bytes(base64.b64decode(r['audio_base64']))
(out/'vik.json').write_text(json.dumps(r['alignment']))
print('Vik Indonesia ready')
