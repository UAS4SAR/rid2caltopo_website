from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import subprocess, json, math, os, sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'_shared'))
import captions, pacing, speech
# Rendered output (slides, narration, segments, mp4, poster, vtt) goes to tutorials/build/<slug>/ (git-ignored).
p=Path(os.environ.get("TUTORIAL_BUILD_DIR", HERE.parents[1]/"build"))/"connect-personal-caltopo-account"
p.mkdir(parents=True, exist_ok=True)
out=p
slides=[
 ('Connect your personal account', ['Use a personal CalTopo account', 'Same steps on Android and Apple', 'Connect your device to the internet, then open RID2Caltopo'], 'In this tutorial, you will connect your personal CalTopo account to RID2Caltopo, so you can choose maps that your account can access. | The steps are the same on Android and Apple devices. || First, connect your device to the internet. Then, open the RID2Caltopo app.'),
 ('Choose Credentials', ['In RID2Caltopo, open the main menu > Settings', 'Find Personal Login Support', 'Select Credentials; tap Sign in'], 'Now, in RID2Caltopo, open the main menu and select Settings. | In Settings, find the section called Personal Login Support. | Select Credentials, then tap Sign in. | New personal logins use Credentials by default. If you previously used Session Cookies, choose Credentials to switch.'),
 ('Continue to CalTopo', ['RID2Caltopo shows a CalTopo sign-in prompt', 'Read it and tap Continue', 'In the sign-in window, sign in to your CalTopo account'], 'RID2Caltopo now shows a CalTopo sign-in prompt. Read the prompt, then tap Continue. || A sign-in window opens. In that window, sign in to the CalTopo account that has access to your maps. | Use the same sign-in provider you normally use for that account.'),
 ('Approve the account sync', ['On the CalTopo activation page, check the confirmation box', 'Tap Sync Account', 'Wait for RID2Caltopo to reload'], 'The sign-in takes you to the CalTopo activation page. On that page, check the confirmation box, then tap Sync Account. | Wait for RID2Caltopo to return and finish loading your account. | If you do not want to approve the sign-in, you can cancel it.'),
 ('Choose your map', ['In RID2Caltopo, open Settings and select the incident', 'Choose Connect to a map; pick Personal credentials', 'Browse and select a map'], 'Connecting the account does not choose a map. Next, in RID2Caltopo, open Settings and choose the incident. Then select Connect to a map. | Choose your personal credentials if needed, then browse to a map and select it. || To publish tracks to a map, choose a map where your account has update permission. | Then, in Settings, turn on Enable live CalTopo publishing.'),
 ('Manage your connection', ['In RID2Caltopo: Settings > Personal Login Support', 'Use Log out to remove this device credential', 'Teams credentials remain separate'], 'To remove the personal credential from this device, open Settings in RID2Caltopo, find Personal Login Support, and choose Log out. | The credential may still appear in your CalTopo account on the CalTopo website, until you remove it there. | Organization Teams credentials remain separate.'),
]
bg='#f3eee7'; dark='#17232d'; orange='#f77a1a'; muted='#62716b'; white='#ffffff'; green='#4bbe8b'
font='/System/Library/Fonts/Supplemental/Arial.ttf'; bold='/System/Library/Fonts/Supplemental/Arial Bold.ttf'
def f(n,b=False): return ImageFont.truetype(bold if b else font,n)
def wrap(text,width,draw,font):
 words=text.split(); lines=[]; line=''
 for word in words:
  candidate=(line+' '+word).strip()
  if draw.textbbox((0,0),candidate,font=font)[2] > width and line: lines.append(line); line=word
  else: line=candidate
 if line: lines.append(line)
 return lines
segments=[]; cues=[]; offset=0
for i,(title,items,narration) in enumerate(slides):
 im=Image.new('RGB',(1280,720),bg); d=ImageDraw.Draw(im)
 d.text((60,35),'RID2Caltopo  •  GETTING STARTED',font=f(19,True),fill=orange)
 d.text((1120,35),f'{i+1:02} / {len(slides):02}',font=f(19,True),fill=dark)
 d.text((60,84),title,font=f(44,True),fill=dark)
 d.rounded_rectangle((60,155,1220,635),radius=22,fill=white,outline='#d6d0c7',width=2)
 d.text((95,190),'PERSONAL CALTOPO ACCOUNT',font=f(16,True),fill=muted)
 for j,item in enumerate(items):
  y=252+j*105; d.ellipse((100,y,142,y+42),fill=green)
  d.text((114,y+7),str(j+1),font=f(24,True),fill=white)
  lines=wrap(item,970,d,f(29,True))
  for k,line in enumerate(lines): d.text((165,y+3+k*34),line,font=f(29,True),fill=dark)
 d.rounded_rectangle((60,684,1220,690),radius=3,fill='#d8d0c6'); d.rounded_rectangle((60,684,60+int(1160*(i+1)/len(slides)),690),radius=3,fill=orange)
 png=p/f'slide-{i}.png'; audio=p/f'speech-{i}.aiff'; segment=p/f'segment-{i}.mp4'; im.save(png)
 timings=speech.synthesize(narration, audio, pacing.RATE_NOV23)
 dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(audio)])); alen=dur; dur=math.ceil((pacing.NARRATION_DELAY+dur+pacing.SCENE_TAIL)*10)/10
 subprocess.run(['ffmpeg','-y','-loglevel','error','-loop','1','-i',str(png),'-i',str(audio),'-t',str(dur),'-vf','format=yuv420p','-r','24','-c:v','libx264','-preset','veryfast','-crf','23','-c:a','aac','-b:a','128k','-af',f'adelay={int(pacing.NARRATION_DELAY*1000)}|{int(pacing.NARRATION_DELAY*1000)},apad',str(segment)],check=True)
 segments.append(segment); cues+=captions.timed_cues(offset+pacing.NARRATION_DELAY, timings); offset+=dur
(p/'concat.txt').write_text(''.join(f"file '{s}'\n" for s in segments))
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',str(p/'concat.txt'),'-c','copy','-movflags','+faststart',str(out/'connect-personal-caltopo-account.mp4')],check=True)
Image.open(p/'slide-0.png').save(out/'connect-personal-caltopo-account-poster.jpg',quality=88)
captions.write_vtt(out/'connect-personal-caltopo-account.vtt', cues)
captions.write_transcript(out/'connect-personal-caltopo-account.transcript.txt', [n for _,_,n in slides])
print(f'Created {offset:.1f} seconds')
