import os,hashlib,subprocess,time,sys
from upload_short import build,load_credentials,upload
def main():
 yt=build('youtube','v3',credentials=load_credentials('token.json'),cache_discovery=False)
 def video(i):return yt.videos().list(part='snippet,status,contentDetails',id=i).execute()['items'][0]
 ch=yt.channels().list(part='snippet,contentDetails',mine=True).execute()['items'][0]
 assert ch['id']==video('q1yiYyNtGj8')['snippet']['channelId']
 print('CHANNEL',ch['snippet']['title'],flush=True)
 title,desc=open('YouTube.txt').read().strip().split('\n\n',1)
 recent=yt.playlistItems().list(part='snippet',playlistId=ch['contentDetails']['relatedPlaylists']['uploads'],maxResults=50).execute()['items']
 match=[v['snippet']['resourceId']['videoId'] for v in recent if v['snippet']['title']==title]
 if match: vid=match[0]
 else:
  assert os.environ['GITHUB_RUN_ATTEMPT']=='1'
  subprocess.run(['openssl','enc','-d','-aes-256-cbc','-pbkdf2','-pass','env:TRANSFER','-in','transfer.bin','-out','short.mp4'],check=True)
  assert hashlib.sha256(open('short.mp4','rb').read()).hexdigest()=='0455c58e4f03f6942288afc9d649de400e2d4992923b37230edec692c6a2c53e'
  vid=upload(yt,'short.mp4',dict(snippet=dict(title=title,description=desc,categoryId='27',defaultLanguage='id',defaultAudioLanguage='id',tags=['fisika kuantum','eksperimen dua celah','interferensi elektron','Kokoh Klepon','sains']),status=dict(privacyStatus='public',selfDeclaredMadeForKids=False)))['id']
 print('SHORT',vid,flush=True)
 for _ in range(45):
  v=video(vid);s=v['status']
  print('VERIFY',s['privacyStatus'],s['uploadStatus'],v['contentDetails']['duration'],flush=True)
  assert v['snippet']['channelId']==ch['id'] and v['snippet']['title']==title
  if s['uploadStatus']=='processed' and s['privacyStatus']=='public':return
  if s['uploadStatus'] in ('rejected','failed'):break
  time.sleep(6)
 sys.exit(1)
try:main()
except Exception as e:print('ERROR',type(e).__name__,getattr(getattr(e,'resp',None),'status',None),getattr(e,'reason','') if type(e).__name__=='HttpError' else '');sys.exit(1)
