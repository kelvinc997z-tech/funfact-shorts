import json,os,base64,urllib.request,urllib.error
from pathlib import Path
def api(route,body=None):
    req=urllib.request.Request("https://api.elevenlabs.io/v1/"+route,headers={"Content-Type":"application/json","xi-api-key":os.environ['ELEVEN_API_KEY']},data=None if body is None else json.dumps(body).encode())
    try:
        with urllib.request.urlopen(req,timeout=110) as r:return json.load(r)
    except urllib.error.HTTPError as e: raise SystemExit("ElevenLabs HTTP "+str(e.code))
texts=[x['say'] for x in json.loads(Path('content-drack/drack-074-tahun-baru-menurut-islam.json').read_text())['segments']]
q=api("user/subscription")
if q['character_limit']-q['character_count'] < 2*sum(map(len,texts)) or q.get('can_extend_character_limit')!=False:
    raise SystemExit('Insufficient included allowance or overage enabled')
out=Path("narasi");out.mkdir()
for i,t in enumerate(texts):
    r=api("text-to-speech/eESTQeTcGUli0jYysKtx/with-timestamps?output_format=mp3_44100_128",{"text":t,"model_id":"eleven_multilingual_v2","language_code":"id","previous_text":texts[i-1] if i else "","next_text":texts[i+1] if i+1<len(texts) else "","voice_settings":{"stability":.70,"similarity_boost":.8,"style":.25,"speed":.93,"use_speaker_boost":True}})
    (out/f'{i}.mp3').write_bytes(base64.b64decode(r['audio_base64']))
    (out/f'{i}.json').write_text(json.dumps(r['alignment']))
    print(f'Senandika {i+1}/{len(texts)}',flush=True)
