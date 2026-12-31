import json, os, re
from upload_short import load_credentials,build
channel='UCxQpoLT-tHXdXhsB86zvozQ'
yt=build('youtube','v3',credentials=load_credentials('token.json'),cache_discovery=False)
me=yt.channels().list(part='contentDetails',mine=True).execute()['items']
assert len(me)==1 and me[0]['id']==channel
def find():
 token=None
 while True:
  page=yt.playlistItems().list(playlistId=me[0]['contentDetails']['relatedPlaylists']['uploads'],part='contentDetails',maxResults=50,pageToken=token).execute()
  ids=','.join(e['contentDetails']['videoId'] for e in page['items'])
  for v in yt.videos().list(part='status,snippet,contentDetails,localizations',id=ids).execute()['items']:
   sn=v['snippet']
   if sn['channelId']==channel and v['status']['privacyStatus']=='public' and re.search(r'garis\s*di\s*pintu',sn['title']+' '+sn.get('description',''),re.I):
    yield v
  token=page.get('nextPageToken')
  if not token:break
for v in find():
 s=v['snippet']
 print('GARIS',v['id'],v['contentDetails']['duration'],json.dumps({k:s.get(k) for k in ['title','description','tags','publishedAt','categoryId','defaultLanguage','defaultAudioLanguage']},ensure_ascii=False),list(v.get('localizations',{})))
