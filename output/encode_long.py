from pathlib import Path
import imageio_ffmpeg as ff,subprocess,json
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parent
p=root/'long'
data=json.loads((p/'timeline.json').read_bytes())
parts=data['timeline']
events=data['events']
def stamp(t):return f'00:{t//60:02}:{t%60:02}'
prev=start=0
entries=['ffconcat version 1.0']
srt=[]
pics=[]
for j,x in enumerate(parts):
    if not x['sec']:continue
    end=x['sec']
    clips=[a for a in events if prev<a['stamp']<=x['stamp']]
    total=0
    for i,a in enumerate(clips):
        dur=min(.28,(clips[i+1]['stamp']-a['stamp'])/1000 if i+1<len(clips) else .14,2/max(len(clips),1))
        total+=dur
        entries+=['file '+a['filename'],f'duration {dur:.5f}']
    name=f'screen{j:02}.jpg'
    im=Image.open(p/x['file']).convert('RGB')
    im.save(p/name,quality=98,subsampling=0)
    im.thumbnail((320,180));pics.append((x['name'],im))
    entries+=['file '+name,f'duration {end-start-total:.5f}']
    srt.append(f"{j}\n{stamp(start)},000 --> {stamp(end)},000\n{x['caption']}\n")
    start=end
    prev=x['stamp']
sheet=Image.new('RGB',(1280,200*((len(pics)+3)//4)),'white')
for k,(label,im) in enumerate(pics):
    a,b=k%4*320,k//4*200
    sheet.paste(im,(a,b));ImageDraw.Draw(sheet).text((a,b+180),label,fill='black')
sheet.save(p/'check.jpg',quality=90)
if start==675:
    entries+=['file '+name]
    (p/'demo.ffconcat').write_text('\n'.join(entries)+'\n')
    (root/'Vaidh_Cues.srt').write_text('\n'.join(srt),encoding='utf-8')
    subprocess.run([ff.get_ffmpeg_exe(),'-v','error','-y','-f','concat','-safe','1','-i','demo.ffconcat','-vf','fps=12:start_time=0,setsar=1,format=yuv420p','-t','675','-c:v','libx264','-threads','6','-preset','veryfast','-crf','16','-movflags','+faststart',str(root/'Vaidh_Walkthrough.mp4')],check=True,cwd=p)
