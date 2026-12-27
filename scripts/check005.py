import json,sys,os
from googleapiclient.discovery import build
from upload_short import load_credentials
from seo import PROFILES
yt=build('youtube','v3',credentials=load_credentials('token.json'))
ch=yt.channels().list(part='snippet,contentDetails',mine=True).execute()['items']
assert len(ch)==1 and ch[0]['id']==PROFILES['kokoh']['channel_id']
print('Channel verified:',ch[0]['snippet']['title'])
if len(sys.argv)>1:
 v=yt.videos().list(part='status,processingDetails,snippet',id=sys.argv[1]).execute()['items'][0]
 assert v['snippet']['channelId']==ch[0]['id']
 print('Scheduled:',v['status'].get('publishAt'))
 assert v['status'].get('publishAt')=='2026-12-28T03:00:00Z'
 print('Video status:',v['status']['privacyStatus'],v['status']['uploadStatus'],v.get('processingDetails',{}).get('processingStatus'))
else:
 items=yt.playlistItems().list(part='snippet',playlistId=ch[0]['contentDetails']['relatedPlaylists']['uploads'],maxResults=50).execute()['items']
 for v in items:
  title=v['snippet']['title'].lower()
  if 'matahari' in title and 'padam' in title: sys.exit('Episode already present. Stop.')
 ids=','.join(z['snippet']['resourceId']['videoId'] for z in items)
 for z in yt.videos().list(part='status,contentDetails',id=ids).execute()['items']:
  if z['status'].get('publishAt','').startswith('2026-12-28T03:'):sys.exit('Slot occupied')
 print('No duplicate in recent uploads')
