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
 status['publishAt']=when
 y.videos().update(part='status',body={'id':i,'status':status}).execute()
def guard():
 assert dt.datetime.now(dt.timezone.utc)<dt.datetime.fromisoformat(slot)-dt.timedelta(minutes=10)
guard()

new='-qoLkl6UDFw'
def wait_for(i,when):
 for _ in range(15):
  if read(i)['status'].get('publishAt')==when:
   return check(i,when)
  time.sleep(3)
 raise SystemExit('Unconfirmed '+i)
o=read(old)
n=read(new)
assert n['snippet']['title']==o['snippet']['title']==c['title']
assert n['status']['uploadStatus']=='processed'
for i in (o,n):assert i['status'].get('publishAt') in (None,slot)
print('Before',o['status'].get('publishAt'),n['status'].get('publishAt'))
if o['status'].get('publishAt'):schedule(old,None)
wait_for(old,None)
if not n['status'].get('publishAt'):
 try:
  schedule(new,slot)
  wait_for(new,slot)
 except Exception:
  if not read(new)['status'].get('publishAt'):
   schedule(old,slot)
   wait_for(old,slot)
  raise
time.sleep(5)
check(old,None);check(new,slot)
