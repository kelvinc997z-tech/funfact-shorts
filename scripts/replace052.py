from upload_short import load_credentials,upload,extras
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from types import SimpleNamespace
from pathlib import Path
import seo,datetime as dt,json,time
y=build('youtube','v3',credentials=load_credentials('/dev/null'))
cid=seo.PROFILES['drack']['channel_id']
assert [x['id'] for x in y.channels().list(mine=True,part='id').execute()['items']]==[cid]
old='a4Prtv97vCk';slot='2026-12-27T10:40:00Z'
c=json.load(open('docs/naskah/preview-052.json'))
k=c['id']
def read(i):
 v=y.videos().list(part='snippet,status,localizations,processingDetails',id=i).execute()['items'][0]
 assert v['snippet']['channelId']==cid and v['status']['privacyStatus']=='private'
 return v
def check(i,when):
 v=read(i)
 assert v['status'].get('publishAt')==when,v['status'].get('publishAt')
 print('Verified',i,'private',when)
 return v
def schedule(i,when):
 status={'privacyStatus':'private'}
 if when:status['publishAt']=when
 y.videos().update(part='status',body={'id':i,'status':status}).execute()
def guard():
 assert dt.datetime.now(dt.timezone.utc)<dt.datetime.fromisoformat(slot)-dt.timedelta(minutes=10)
guard()
v=check(old,slot)
assert v['snippet']['title']==c['title']
body={'snippet':{a:v['snippet'][a] for a in ('title','description','tags','categoryId','defaultLanguage','defaultAudioLanguage') if a in v['snippet']},'status':{'privacyStatus':'private','selfDeclaredMadeForKids':False}}
if v.get('localizations'):body['localizations']=v['localizations']
new=upload(y,'gift/'+k+'.mp4',body,','.join(body))['id']
print('NEW',new,flush=True)
for _ in range(60):
 s=check(new,None)['status']['uploadStatus']
 if s=='processed':break
 assert s=='uploaded'
 time.sleep(10)
else:raise SystemExit('processing')
y.thumbnails().set(videoId=new,media_body=MediaFileUpload('site/thumbs/'+k+'.jpg')).execute()
extras(y,new,SimpleNamespace(props='gift/'+k+'.props.json',playlist=c['playlist'],publish_at=slot),c)
guard();check(old,slot);check(new,None)
schedule(old,None)
check(old,None)
try:
 schedule(new,slot)
 check(new,slot)
except Exception:
 if not read(new)['status'].get('publishAt'):
  schedule(old,slot)
  check(old,slot)
 raise
check(old,None);check(new,slot)
