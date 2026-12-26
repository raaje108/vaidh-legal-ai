from pathlib import Path
import json, numpy as np, subprocess as sp, imageio_ffmpeg as ff, sys, wave
from PIL import Image, ImageDraw, ImageFont
p=Path(__file__).resolve().parent
root=p.parents[1]; src=root/'My_narration.mp4'; work=p.parent/'long'; exe=ff.get_ffmpeg_exe()
def run(*args):sp.run([exe,'-hide_banner','-loglevel','warning','-y',*map(str,args)],cwd=p,check=True)
# Intervals to remove from both tracks, measured on the unmodified phone recording.
cuts=[(5.26,6.4),(26.03,27.10),(33.23,33.57),(53.62,57.56),(65.02,65.49),(66.64,67.61),(86.87,88.84),(113.29,115.11),(127.34,127.84),(135.68,136.44),(138.98,139.42),(144.39,145.38),(146.88,149.10),(166.86,167.97),(184.77,186.4),(199.65,200.21),(203.24,204.96),(225.38,226.19),(229.02,230.84),(233.28,233.8),(244.40,245.12),(260.02,260.55),(273.7,275.92),(282.1,282.61),(300.54,301.22),(315.4,315.88),(333.32,333.59),(347.19,347.51),(351.88,352.69),(388.36,392.37),(404.33,405.47),(413.28,415.50),(424.65,425.7),(434.39,435.28),(446.84,447.37),(460.53,461.34),(472.16,473.02),(478.53,479.18),(490.61,491.30),(497.41,503.81),(515.2,516.45),(550.88,552.19)]
F=lambda t:round(t*30)
start=F(.68);stop=F(564.77)
pairs=[(F(a),F(b)) for a,b in cuts]
ranges=list(zip([start]+[b for a,b in pairs],[a for a,b in pairs]+[stop]))
def frame(t):return sum(max(0,min(F(t),b)-a) for a,b in ranges)
total=frame(565)
print(total,total/30,flush=True)
if 'audio' in sys.argv:
 run('-loglevel','error','-i',src,'-vn','-ar','48000','-ac','1','-f','f32le','raw.bin')
 audio=np.fromfile(p/'raw.bin',dtype='<f4')
 chunks=[]
 for a,b in ranges:
    z=audio[a*1600:b*1600].copy()
    ramp=np.linspace(0,1,320)
    z[:320]*=ramp;z[-320:]*=ramp[::-1]
    chunks.append(z)
 np.concatenate(chunks).tofile(p/'cut.bin')
 np.concatenate([np.r_[z[:min(len(z)//2,24000)],z[-min(len(z)//2,24000):]] for z in chunks]).astype('float32').tofile(p/'qa.bin')
 run('-loglevel','error','-f','f32le','-ar','48000','-ac','1','-i','qa.bin','-b:a','64k','qa.mp3')
 run('-loglevel','error','-f','f32le','-ar','48000','-ac','1','-i','cut.bin','-af',f'highpass=f=75,afftdn=nr=6:nf=-48,acompressor=threshold=0.18:ratio=2:attack=12:release=160:makeup=1.26,loudnorm=I=-16:TP=-1.6:LRA=9,aresample=48000,afade=in:d=0.15,afade=out:st={total/30-.36}:d=0.35','-c:a','aac','-b:a','160k','voice.m4a')
if 'camera' in sys.argv:
 expr='+'.join(f'between(n,{a},{b-1})' for a,b in ranges)
 run('-loglevel','error','-i',src,'-an','-vf',f"fps=30,select='{expr}',setpts=N/(30*TB),crop=480:708:0:76,scale=320:472:flags=lanczos,eq=contrast=1.045:brightness=0.012:saturation=1.04,setsar=1",'-c:v','libx264','-threads','4','-crf','14','-preset','veryfast','face.mp4')

if 'screen' in sys.argv:
 data=json.loads((work/'timeline.json').read_bytes())
 scenes=data['timeline'][1:]
 starts=[0,33.38,57.34,73.40,79.55,87.7,114.8,136.16,145.23,155.69,167.66,186.03,200,213.68,221.95,234,247.6,260.34,275.6,289.48,315.75,333.49,352.62,369.29,388.0,395.9,405.1,425.34,447.22,461,482.19,490.97,505.06,516.1,551.7]
 chapters=['The payment dispute','Reading scanned documents','Comparing the evidence','Corrections and claim checks','Legal research','Following citations','Learning to rank passages','Meeting minutes','Client separation','Handling an outage','Search performance','Closing thoughts']
 notes="""1|Case review|Two accounts of the same invoice|Aster Components and Horizon Assemblies disagree about how much was paid.
2|English OCR|0 errors in 318 characters|The word “NOT” changes the meaning of the payment statement.
2|Hindi OCR|1 error in 307 characters|The scan lost one punctuation mark in the controlled test.
2|Linked details|Amounts and dates|Each matched detail links to its source on the page.
2|Source evidence|Check the wording|The reviewer can compare the extracted value with the original scan.
3|Party statements|₹80,000 vs ₹4,80,000|The petition leaves the receipt date blank. The app preserves that gap.
3|Traceability|Reply v1, page 1|A party’s statement alone cannot confirm a bank transfer.
4|Original reply|28 March 2026|The saved citation points to the exact version used during review.
4|Corrected reply|30 March 2026|Only the date changes. The original amount stays the same.
4|Saved evidence|Version 1 remains available|The warning identifies the earlier document as superseded.
4|Claims C03 and C04|Same claim, different evidence|Only the original reply supports the 28 March statement.
5|Client A petition|A disputed no-dues certificate|Can the client still pursue a payment claim or arbitration?
5|Search index|7,807 passages|241 judgments and 3 statutory extracts cover one million words.
5|Public source|Read the quotation in context|Each answer links back to the supporting text.
5|Sparse search|BM25|The search rewards distinctive words shared by the question and passage.
5|Dense search|MiniLM|Each passage is represented by a vector with 384 dimensions.
5|Hybrid search|Reciprocal rank fusion|The winning passage ranked first for words and second for meaning.
6|Knowledge graph|10 records and 12 links|The graph follows references between public legal sources.
6|Citation evidence|Saw Pipes and Fateh Chand|A mention establishes a link. The passage still needs a relevance check.
6|Graph evaluation|0.83 to 0.50|Average Recall@5 fell across three queries. The Q01 hit dropped from fourth to ninth.
7|Logistic regression|60 training pairs|Twelve questions span six case families. Related cases stay together.
7|Hard negative|Row 11 vs row 15|The earlier rates differ from the Supreme Court’s final direction of 9%.
7|Feature comparison|0.70 to 0.75|Adding semantic similarity improved average Recall@5 on ten public queries.
7|Model selection|A validation tie|Both models scored 0.875 MRR@5. The simpler lexical model won the tie.
8|Predicted roles|BERT Tiny|Fine-tuned on 3,893 spans to identify 12 roles in meeting transcripts.
8|Action items|Who owns the task?|The certificate request has no assigned owner or deadline.
8|Decision tracking|A proposal was deferred|The meeting gave no authority to send the demand letter.
8|337 evaluation spans|0.052 to 0.753|Macro-F1 gives each of the 12 roles equal weight. Dates still need review.
9|Aster Components|INV-2026-017|The corrected reply states ₹4,80,000 on 30 March 2026.
9|Malabar Trading|INV-2026-017|The same invoice ID now returns ₹1,60,000 on 7 April 2026.
10|Failure test|Encoder outage|The test simulates loss of the model used for semantic search.
10|Recovery|Keyword search stays available|The app displays a warning and skips its answer section.
10|Manual review|Ranked evidence|The user can still open the underlying legal passages.
11|Median retrieval time|17.78 to 7.88 ms|Pre-normalising vectors reduced latency by 56%. The top 20 results stayed identical.
12|Next steps|Evidence a reviewer can check|Improve citation ranking and distinguish historical dates from deadlines.""".splitlines()
 assert len(scenes)==len(starts)==len(notes)
 def font(n,f='segoeui'):return ImageFont.truetype('C:/Windows/Fonts/'+f+'.ttf',n)
 bg='#0B3031';mint='#ADE6CA';white='#F8F9F3'
 def lines(msg,f,y,w=267):
    line=''
    for word in msg.split():
        if d.textlength(line+' '+word,font=f)>w and line:
            d.text((1626,y),line,font=f,fill=col,anchor='lt')
            y+=f.size+9;line=''
        line=(line+' '+word).strip()
    d.text((1626,y),line,font=f,fill=col,anchor='lt')
    return y+f.size
 files=['ffconcat version 1.0'];clock=0
 def add(fname,end):
    global clock
    if end<=clock:return
    files.extend(['file '+fname,'duration %.6f'%((end-clock)/25)])
    clock=end
 marks=[';FFMETADATA1','title=Vaidh • Applied AI Developer Internship','artist=Vaidh']
 last=0
 for i,(scene,t,note) in enumerate(zip(scenes,starts,notes)):
    c,tag,head,msg=note.split('|');c=int(c)
    begin=round(frame(t)*25/30);end=round(frame((starts+[565])[i+1])*25/30)
    if c!=last:
        if last:marks+=['END='+str(begin*40)]
        marks.extend(['[CHAPTER]','TIMEBASE=1/1000','START='+str(begin*40),'title='+chapters[c-1]])
    last=c
    base=Image.new('RGB',(1920,1080),bg);d=ImageDraw.Draw(base)
    d.text((38,42),'Vaidh',font=font(49,'georgia'),fill=white,anchor='lm')
    d.line((191,25,191,64),fill='#54837B',width=2)
    d.text((220,46),'Legal research assistant',font=font(27),fill=mint,anchor='lm')
    d.text((1884,46),'Exploration Lab, IIT Kanpur   /   Applied AI Developer Internship',font=font(23),fill='#D4E6DF',anchor='rm')
    d.rectangle((1600,562,1920,990),fill='#123E3C')
    d.rectangle((1626,604,1681,608),fill=mint)
    col=mint;y=lines(tag.upper(),font(19,'segoeuib'),632)
    col=white;y=lines(head,font(31,'segoeuib'),y+26)
    col='#E0ECE7';y=lines(msg,font(22),y+28)
    if y>970:print('overflow',i,y)
    d.text((38,1033),f'{c:02}   /   12',font=font(25,'segoeuib'),fill=mint,anchor='lm')
    d.text((204,1033),chapters[c-1],font=font(32,'segoeuib'),fill=white,anchor='lm')
    for k in range(12):d.rounded_rectangle((1218+56*k,1031,1264+56*k,1037),3,fill=mint if k<c else '#3C605F')
    stamps=[z for z in data['events'] if data['timeline'][i]['stamp']<z['stamp']<=scene['stamp']]
    if len(stamps)>9:stamps=stamps[:4]+stamps[-5:]
    if i==0:stamps=[]
    for k,st in enumerate(stamps):
        base.paste(Image.open(work/st['filename']),(0,90));name=f'm{i}_{k}.jpg';base.save(p/name,quality=94,subsampling=2);add(name,begin+2*(k+1))
    base.paste(Image.open(work/scene['file']),(0,90));name=f's{i}.jpg';base.save(p/name,quality=98,subsampling=2);add(name,end)
 marks+=['END='+str(clock*40)]
 (p/'chapters.txt').write_text('\n'.join(marks)+'\n',encoding='utf-8')
 (p/'screen.ffconcat').write_text('\n'.join(files+['file '+name])+'\n')
if 'render' in sys.argv:
 run('-loglevel','error','-f','concat','-i','screen.ffconcat','-i','face.mp4','-i','voice.m4a','-i','chapters.txt','-filter_complex','[0:v]scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,fps=30,setsar=1[bg];[bg][1:v]overlay=1600:90:shortest=1,fade=t=out:st=510.52:d=0.46[v]','-map','[v]','-map','2:a','-map_chapters','3','-map_metadata','3','-t','511','-c:v','libx264','-threads','6','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','copy','-movflags','+faststart',root/'Vaidh_Final_Submission.mp4')
