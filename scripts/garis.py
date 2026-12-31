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

#GarisDiPintu #Klepon #LaguTentangAyah""",
 tags=common+['lirik Garis di Pintu','Garis di Pintu official music video','lagu Klepon','pop ballad Indonesia','lagu Indonesia tentang ayah','video musik Indonesia','lagu pop Indonesia','lagu untuk orang tua']),
 short:dict(title='Aku yang Tumbuh, Ayah yang Mencatat | Garis di Pintu - Klepon #Shorts',
 description="""Siapa yang dulu mengukur tinggi badanmu di pintu rumah? Ini cuplikan “Garis di Pintu” dari Klepon, lagu tentang ayah dan anak yang akhirnya bergantian memegang pensil.

Dengarkan lagu lengkapnya di Drack Bercerita. Cari “Garis di Pintu - Klepon” di tab Video.
https://youtu.be/yyX_AAY_EGw

#GarisDiPintu #AyahDanAnak #Shorts""",
 tags=common+['Garis di Pintu Shorts','cuplikan lagu Garis di Pintu','lagu ayah','kenangan bersama ayah','lagu pendek tentang ayah','cerita ayah dan anak','Shorts Indonesia','musik Indonesia'])
}
def clean(desc):
 return desc.replace('Musik dan vokal dibuat dengan bantuan AI.\n','').replace('\n\n\n','\n\n')
def verify(v):
 sn=v['snippet'];n=new[v['id']]
 assert sn['title']==n['title'] and set(sn['tags'])==set(n['tags'])
 assert clean(sn['description'])==n['description']
 assert clean(v['localizations']['id']['description'])==n['description']
 return sn['description']==n['description']==v['localizations']['id']['description']
for vid,v in before.items():
 if verify(v) or os.getenv('APPLY')!='true':continue
 s=v['snippet']
 body={k:s[k] for k in ('title','categoryId','tags','defaultLanguage','defaultAudioLanguage') if k in s}
 body['description']=clean(s['description'])
 loc={**v['localizations'],'id':dict(title=s['title'],description=body['description'])}
 yt.videos().update(part='snippet,localizations',body=dict(id=vid,snippet=body,localizations=loc)).execute()
import time
for _ in range(10):
 after=read()
 if all(verify(v) for v in after.values()):break
 time.sleep(5)
for vid,v in after.items():
 assert verify(v)
 print('VERIFIED',vid,v['status']['privacyStatus'],v['snippet']['title'],len(v['snippet']['tags']),v['snippet']['description'].count('LIRIK'))
