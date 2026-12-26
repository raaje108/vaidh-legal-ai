"""Encode a local Chrome screencast with reading pauses. No microphone or remote service."""
import json
import subprocess
from pathlib import Path
import imageio_ffmpeg
from textwrap import wrap

root=Path(__file__).resolve().parent
work=root/"output/playwright"
exe=imageio_ffmpeg.get_ffmpeg_exe()
info=json.loads((work/"timeline.json").read_bytes())
events=info["events"]
chapters=info["timeline"]
def run(*args):
    subprocess.run([exe,"-loglevel","error","-y",*args],cwd=work,check=True)
def tc(t):
    return f"0:{t//60:02}:{t%60:02}.00"

lines=["ffconcat version 1.0"]
subtitles=["""[Script Info]
ScriptType: v4.00+
PlayResX: 1440
PlayResY: 1080
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Body,Segoe UI,32,&H00F9FAFA,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,4,190,10,0,1
Style: Count,Segoe UI,28,&H00BFE3A1,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,4,30,10,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"""]
t=0
previous=0
run("-f","concat","-safe","1","-i","frames.lst","-vf","setpts=N/(25*TB),setsar=1,format=yuvj420p","-q:v","1","still%02d.jpg")
for j,part in enumerate(chapters,1):
    frames=[f for f in events if previous<f["stamp"]<=part["stamp"]]
    seconds=part["sec"]
    duration=0
    for k,f in enumerate(frames):
        diff=(frames[k+1]["stamp"]-f["stamp"]) if k+1<len(frames) else 180
        delay=min(.32,diff/1000,2.4/len(frames))
        duration+=delay
        lines.extend(["file '"+f["filename"]+"'",f"duration {delay}"])
    lines.extend([f"file 'still{j:02}.jpg'",f"duration {seconds-duration}"])
    previous=part["stamp"]
    body=r"\N".join(wrap(part["caption"],76))
    for style,x,caption in [("Count",36,f"{j:02}  /  20"),("Body",190,body)]:
        subtitles.append(f"Dialogue: 0,{tc(t)},{tc(t+seconds)},{style},,0,0,0,,{{\\pos({x},1020)}}{caption}")
    t+=seconds
lines.append("file 'still20.jpg'")
(work/"demo.ass").write_text("\n".join(subtitles),encoding="utf-8")
(work/"demo.ffconcat").write_text("\n".join(lines),encoding="ascii")
run("-f","concat","-safe","1","-reinit_filter","0","-i","demo.ffconcat","-vf","fps=12:start_time=0,pad=1440:1080:0:0:color=0x103D39,ass=demo.ass,format=yuv420p","-c:v","libx264","-threads","4","-preset","veryfast","-crf","17","-movflags","+faststart","-t",str(t),str(root/"Vaidh_Demo.mp4"))
print(t)
