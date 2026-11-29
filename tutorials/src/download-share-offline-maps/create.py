from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import subprocess, json, math, os, sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'_shared'))
import captions, pacing, speech
# Rendered output (slides, narration, segments, mp4, poster, vtt) goes to tutorials/build/<slug>/ (git-ignored).
p=Path(os.environ.get("TUTORIAL_BUILD_DIR", HERE.parents[1]/"build"))/"download-share-offline-maps"
p.mkdir(parents=True, exist_ok=True)
out=p
slides=[
 ('Prepare maps before you go', ['Connect your device to the internet', 'In RID2Caltopo, open the operational map', 'Frame the area you need'], 'Prepare offline maps while you still have an internet connection. | First, make sure your device is connected to the internet. || Then, in RID2Caltopo, open the operational map, and pan and zoom to the area you need. | You can also choose an available map boundary in the next step.'),
 ('Choose the download area', ['On the map: settings gear > Download Map', 'Choose Current Visible Map', 'Or choose an available boundary'], 'Now, on the map in RID2Caltopo, open the map settings gear and choose Download Map. || Under Area, choose Current Visible Map, or select an available map boundary. | The download uses the selected area’s bounding rectangle.'),
 ('Select maps and terrain', ['Select USGS Scanned Topo or USFS Topo', 'Choose zoom levels and Contours', 'Optionally include DEM and AOL'], 'On the same Download Map screen, choose U.S.G.S. Scanned Topo or U.S.F.S. Topo, and set the zoom levels you need. | You can also include Contours, D.E.M. elevation data, and one-meter A.O.L. obstacle tiles when needed. | Larger areas and higher detail require more time and space.'),
 ('Download and verify', ['Review the estimate and storage', 'Tap Start; wait for completion', 'Retry any failed downloads'], 'Review the estimated download and the available storage. | Reduce the area or detail, or adjust the map cache limit in Manage Storage if needed. || Then tap Start, and wait for the download to finish. | If anything fails, use Retry before you leave internet coverage.'),
 ('Prepare a map package', ['On the map, frame the area to share', 'Map settings > Map Management', 'Export Map Package > Prepare'], 'Now, to share maps with another device, start on the map in RID2Caltopo. Frame the area you want to share. || Open the map settings gear, choose Map Management, then Export Map Package. | Select the data you need, and tap Prepare Map Package. | Export uses cached data in the current visible region. It does not download anything.'),
 ('Know what is included', ['USGS and USFS basemaps when cached', 'Contours, DEM, AOL, and mapping layers', 'Credentials are not included'], 'Before you send it, check what the package includes. | By default, the package includes available cached U.S.G.S. and U.S.F.S. basemaps, contours, D.E.M., and A.O.L., plus available R 2 C mapping layers. | Check your selections before preparing it. | O.S.M. and Esri basemaps and credentials are not included.'),
 ('Send and import the package', ['Android: scan the package QR', 'Apple: share the prepared ZIP', 'Receiver: main menu > Import Config'], 'Now send the package to the other device. || On Android, connect both devices to the same Wi-Fi or hotspot, and keep the package Q R panel open on the sending device. | On the receiving device, open the main menu, choose Import Config, and scan the Q R code. || On Apple, use Share Map Package on the sending device to send the prepared ZIP. | On the receiving device, open the main menu, choose Import Config, and choose the file. || Wait for the import to complete.'),
 ('Check before the mission', ['Select the downloaded map layer', 'Verify the area and detail offline', 'Confirm package contents on each device'], 'Before departure, test with the internet unavailable. | In RID2Caltopo, select the downloaded map layer, and verify the area and the detail you need. | On each receiving device, confirm that the imported map and terrain data are present. | Review the results before relying on them in the field.'),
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
 d.text((60,35),'RID2Caltopo  •  OFFLINE MAPS',font=f(19,True),fill=orange)
 d.text((1120,35),f'{i+1:02} / {len(slides):02}',font=f(19,True),fill=dark)
 d.text((60,84),title,font=f(44,True),fill=dark)
 d.rounded_rectangle((60,155,1220,635),radius=22,fill=white,outline='#d6d0c7',width=2)
 d.text((95,190),'OFFLINE PREPARATION',font=f(16,True),fill=muted)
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
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',str(p/'concat.txt'),'-c','copy','-movflags','+faststart',str(out/'download-share-offline-maps.mp4')],check=True)
Image.open(p/'slide-0.png').save(out/'download-share-offline-maps-poster.jpg',quality=88)
captions.write_vtt(out/'download-share-offline-maps.vtt', cues)
captions.write_transcript(out/'download-share-offline-maps.transcript.txt', [n for _,_,n in slides])
print(f'Created {offset:.1f} seconds')
