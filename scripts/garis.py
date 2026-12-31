import json, os, re
from upload_short import load_credentials,build
channel='UCxQpoLT-tHXdXhsB86zvozQ'
yt=build('youtube','v3',credentials=load_credentials('token.json'),cache_discovery=False)
me=yt.channels().list(part='contentDetails',mine=True).execute()['items']
assert len(me)==1 and me[0]['id']==channel
music='yyX_AAY_EGw'
short='fCUH6E7Xjqg'
target={music:'PT5M39S',short:'PT1M38S'}
def read():
 rows=yt.videos().list(part='snippet,status,contentDetails,localizations',id=','.join(target)).execute()['items']
 assert {v['id'] for v in rows}==set(target)
 for v in rows:
  assert v['snippet']['channelId']==channel and v['status']['privacyStatus']=='public'
  assert v['contentDetails']['duration']==target[v['id']] and 'garis di pintu' in v['snippet']['title'].lower()
 return {v['id']:v for v in rows}
before=read()
common=['Garis di Pintu','Klepon','Garis di Pintu Klepon','Klepon Garis di Pintu','lagu tentang ayah','lagu untuk ayah','lagu ayah dan anak','aku yang tumbuh ayah yang mencatat','garis di pintu naik pelan pelan','kasih sayang ayah','lagu keluarga Indonesia','Drack Bercerita']
s=before[music]['snippet']
desc=s['description']
if desc.count('LIRIK')==2:
 assert desc[:len(desc)//2]==desc[len(desc)//2:]
lyrics=desc.split('LIRIK',1)[1].split('KREDIT',1)[0].strip()
assert lyrics.startswith('Umur tujuh') and lyrics.endswith('sampai senja')
new={
 music:dict(title='Garis di Pintu - Klepon | Lagu tentang Ayah (Official Music Video)',
 description=f"""“Garis di Pintu” dari Klepon adalah lagu tentang ayah dan anak. Dulu Ayah mengukur tinggi anaknya dengan pensil di pintu rumah. Bertahun-tahun kemudian, pensil itu berpindah tangan.

“Aku yang tumbuh, Ayah yang mencatat.”

Dari lutut yang luka saat mengejar layangan sampai dasi yang dibetulkan di hari pernikahan, ada banyak cara Ayah bilang sayang tanpa mengucapkannya. Apa hal kecil yang paling kamu ingat dari ayahmu?

Tonton juga cuplikannya di Drack Bercerita
https://www.youtube.com/shorts/fCUH6E7Xjqg

LIRIK

{lyrics}

KREDIT
Judul: Garis di Pintu
Artis: Klepon
Genre: Pop Ballad
Musik dan vokal dibuat dengan bantuan AI.

#GarisDiPintu #Klepon #LaguTentangAyah""",
 tags=common+['lirik Garis di Pintu','Garis di Pintu official music video','lagu Klepon','pop ballad Indonesia','lagu Indonesia tentang ayah','video musik Indonesia','lagu pop Indonesia','lagu untuk orang tua']),
 short:dict(title='Aku yang Tumbuh, Ayah yang Mencatat | Garis di Pintu - Klepon #Shorts',
 description="""Siapa yang dulu mengukur tinggi badanmu di pintu rumah? Ini cuplikan “Garis di Pintu” dari Klepon, lagu tentang ayah dan anak yang akhirnya bergantian memegang pensil.

Dengarkan lagu lengkapnya di Drack Bercerita. Cari “Garis di Pintu - Klepon” di tab Video.
https://youtu.be/yyX_AAY_EGw

Musik dan vokal dibuat dengan bantuan AI.

#GarisDiPintu #AyahDanAnak #Shorts""",
 tags=common+['Garis di Pintu Shorts','cuplikan lagu Garis di Pintu','lagu ayah','kenangan bersama ayah','lagu pendek tentang ayah','cerita ayah dan anak','Shorts Indonesia','musik Indonesia'])
}
import hashlib
expected={short:'9702acaa5065856e806ff083450dc3a065dcb16f3f9e160d698b08cce23f5497',music:'39913eb789ea3ed196788b70843ec9fe9e891b7fabadebbc4062f0b6fc5ec725'}
def digest(sn):
 return hashlib.sha256(json.dumps([sn.get(k) for k in ('title','description','tags')],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def matches(v,n):
 s=v['snippet']
 return all(s.get(k)==n[k] for k in n) and all(v['localizations']['id'][k]==n[k] for k in ['title','description'])
changes={}
for vid,v in before.items():
 print("CHECK",vid,v["snippet"]["title"],len(v["snippet"].get("tags",[])),len(v["snippet"]["description"]),v.get("localizations",{}).get("id",{}).get("title"),digest(v["snippet"]))
 for k in new[vid]:
  if v["snippet"].get(k)!=new[vid][k]: print("DIFF",k,repr(v["snippet"].get(k))[:2500])
 if os.getenv("APPLY")!="true":continue
 n=new[vid]
 s=v['snippet']
 assert len(n['title'])<=100 and len(n['description'].encode())<5000 and sum(len(t)+3 for t in n['tags'])<500
 assert s['defaultLanguage']=='id'
 print('SEO',vid,n['title'],len(n['description']),len(n['tags']))
 if matches(v,n):continue
 assert digest(s)==expected[vid], 'Metadata changed. Review first.'
 body={k:s[k] for k in ('categoryId','defaultLanguage','defaultAudioLanguage') if k in s}
 loc=dict(v.get('localizations',{}))
 loc['id']={k:n[k] for k in ('title','description')}
 changes[vid]=dict(id=vid,snippet={**body,**n},localizations=loc)
if os.getenv('APPLY')=='true':
 for vid,body in changes.items():
  assert digest(read()[vid]['snippet'])==expected[vid]
  yt.videos().update(part='snippet,localizations',body=body).execute()
 import time
 for _ in range(5):
  after=read()
  if all(matches(v,new[vid]) for vid,v in after.items()):break
  time.sleep(4)
 for vid,v in after.items():
  assert matches(v,new[vid])
  assert all(before[vid]['snippet'].get(k)==v['snippet'].get(k) for k in ['publishedAt','categoryId','defaultLanguage','defaultAudioLanguage'])
  print('VERIFIED',vid,v['status']['privacyStatus'],v['snippet']['title'],len(v['snippet']['tags']))
