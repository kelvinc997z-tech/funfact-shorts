import json, pathlib, seo
from upload_short import load_credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
yt=build('youtube','v3',credentials=load_credentials('/dev/null'))
ids='otKAE7gv9zs q1yiYyNtGj8 ZNiw26LC9hw R0KWjd80q-g CB3Z4sj21LI'.split()
data=json.load(open('site/data/videos.json'))
owner=yt.channels().list(part='id',mine=True).execute()['items'][0]['id']
def read():
 return {v['id']:v for v in yt.videos().list(part='snippet,status',id=','.join(ids)).execute()['items']}
before=read()
for i,k in enumerate(ids,1):
 sid=data[k]['sid']
 assert sid.startswith(f'kokoh-long-{i:03}-') and before[k]['snippet']['channelId']==owner
 c=json.load(open('content-kokoh-long/'+sid+'.json'))
 sn=before[k]['snippet']
 norm=lambda x:' '.join(x.split())
 tags=lambda x:sorted(set(t.strip().casefold() for t in x))
 print('SEO',k,'judul',norm(sn['title'])==norm(c['title']),'deskripsi',norm(sn['description'])==norm(seo.with_answers(c)),'tag',tags(sn.get('tags',[]))==tags(c['tags']),flush=True)
for k in ids:
 f='site/thumbs/'+data[k]['sid']+'.jpg'
 res=yt.thumbnails().set(videoId=k,media_body=MediaFileUpload(f,mimetype='image/jpeg')).execute()
 assert res.get('items')
 print('OK',k,flush=True)
for k,v in read().items():
 assert all(v['status'].get(j)==before[k]['status'].get(j) for j in ['privacyStatus','publishAt'])
 print(k,v['status']['privacyStatus'],v['status'].get('publishAt',''))
