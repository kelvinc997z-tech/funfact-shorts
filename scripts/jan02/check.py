import os,json,sys
sys.path.insert(0,'scripts')
from upload_short import load_credentials,build
for ch,cid,slot,probe in [('drack','UCxQpoLT-tHXdXhsB86zvozQ','10:40','amalan yang paling dicintai'),('kokoh','UC9A8-dTNpzC6nVMmsyiB3ng','14:00','karachay')]:
 os.environ['YT_REFRESH_TOKEN']=os.environ[ch.upper()+'_RT']
 y=build('youtube','v3',credentials=load_credentials('token.json'),cache_discovery=False)
 me=y.channels().list(part='contentDetails',mine=True).execute()['items']
 assert len(me)==1 and me[0]['id']==cid
 token=None
 while True:
  page=y.playlistItems().list(playlistId=me[0]['contentDetails']['relatedPlaylists']['uploads'],part='contentDetails',maxResults=50,pageToken=token).execute()
  ids=','.join(e['contentDetails']['videoId'] for e in page['items'])
  for v in y.videos().list(part='status,snippet',id=ids).execute()['items']:
   if probe in v['snippet']['title'].casefold() or v['status'].get('publishAt','').startswith('2027-01-02T'+slot):
    print('CHECK occupied',ch,v['id'],v['status'].get('publishAt'),v['status']['privacyStatus']);sys.exit(1)
  token=page.get('nextPageToken')
  if not token:break
 print('CHECK free',ch)
