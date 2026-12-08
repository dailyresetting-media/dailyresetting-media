import subprocess, os
from PIL import Image, ImageDraw, ImageFont
FPS=30
AB="/home/claude/fonts/ArchivoBlack.woff"; IN="/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"; INB="/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
CREAM=(242,239,232); INK=(22,21,15); ACC=(201,68,27); ACC2=(240,138,93); ORANGE=(232,87,42)
HANDLE="@dailyresetting"
def F(p,s): return ImageFont.truetype(p,s)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def wrap(text,font,maxw):
    lines=[];cur=[]
    for w in text.split():
        t=" ".join(cur+[w])
        if cur and font.getlength(t)>maxw: lines.append(cur);cur=[w]
        else: cur.append(w)
    lines.append(cur);return lines
def layout(blocks,x0=100,maxw=880):
    items=[];y=0;wi=0
    for text,font,color,lh,gap in blocks:
        for line in wrap(text,font,maxw):
            x=x0
            for w in line:
                items.append((w,font,color,x,y,wi)); wi+=1
                x+=font.getlength(w+" ")
            y+=lh
        y+=gap
    return items,y
# ---------- reels ----------
def reel(outname,scenes,W=1080,H=1920):
    """scenes: list of (dur,bg,blocks,fg)"""
    parts=[]
    total=len(scenes)
    for idx,(dur,bg,blocks,fg) in enumerate(scenes):
        items,h=layout(blocks); y0=(H-h)//2-60
        fs=F(IN,34); tmp=f"/tmp/{outname}_{idx}.tmp.mp4"; fin=f"/tmp/{outname}_{idx}.mp4"
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
            "-c:v","libx264","-crf","18","-preset","veryfast","-pix_fmt","yuv420p",tmp],stdin=subprocess.PIPE)
        n=int(dur*FPS); acc=ACC if bg==CREAM else ACC2
        for f in range(n):
            t=f/FPS
            img=Image.new("RGB",(W,H),bg); ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
            d.text((100,210),HANDLE,font=fs,fill=fg+(200,))
            for w,font,color,x,y,i in items:
                a=ease((t-0.15-i*0.11)/0.28)
                if a<=0: continue
                d.text((x,y0+y+int(36*(1-a))),w,font=font,fill=color+(int(255*a),))
            if total>1:
                seg=(W-200)/total
                for k in range(total):
                    fl=1 if k<idx else (t/dur if k==idx else 0)
                    d.rounded_rectangle((100+k*seg+4,1580,100+(k+1)*seg-4,1588),4,fill=fg+(60,))
                    if fl>0: d.rounded_rectangle((100+k*seg+4,1580,100+k*seg+4+(seg-8)*fl,1588),4,fill=acc+(255,))
            img.paste(ov,(0,0),ov)
            p.stdin.write(img.tobytes())
        p.stdin.close(); assert p.wait()==0; os.replace(tmp,fin); parts.append(fin)
    lst=f"/tmp/{outname}.txt"; open(lst,"w").write("".join(f"file '{x}'\n" for x in parts))
    out=f"/home/claude/out/{outname}.mp4"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",lst,"-c","copy","-movflags","+faststart",out],check=True)
    # cover frame
    subprocess.run(["ffmpeg","-y","-loglevel","error","-sseof","-0.5","-i",out,"-frames:v","1",f"/home/claude/out/{outname}_check.png"],check=True)
    return out
H1=lambda:F(AB,112); H2=lambda:F(AB,92); NUM=lambda:F(AB,200); BODY=lambda:F(IN,50); CTA=lambda:F(INB,52); QT=lambda:F(AB,104)
def quote_reel(outname,text,bg,fg,mark):
    scenes=[(5.5,bg,[("“",F(AB,220),mark,160,0),(text,QT(),fg,112,0)],fg),
            (2.5,bg,[("Save this.",H2(),fg,102,30),("Follow "+HANDLE+" for a daily reset.",CTA(),mark,66,0)],fg)]
    return reel(outname,scenes)
# ---------- carousel slides (1080x1350) ----------
def slide(path,kind,n,t,**k):
    W,H=1080,1350; bg=k.get("bg",CREAM); fg=k.get("fg",INK)
    img=Image.new("RGB",(W,H),bg); d=ImageDraw.Draw(img)
    d.text((96,88),HANDLE,font=F(IN,28),fill=fg)
    tt=f"{n} / {t}"; d.text((W-96-F(IN,28).getlength(tt),88),tt,font=F(IN,28),fill=fg)
    def draw_blocks(blocks,center=True,top=None):
        items,h=layout(blocks,96,888)
        y0=top if top is not None else (H-h)//2
        for w,font,color,x,y,i in items: d.text((x,y0+y),w,font=font,fill=color)
    if kind=="cover":
        draw_blocks([(k["head"],F(AB,116),fg,120,40),(k["sub"],F(IN,44),fg,58,0)])
    elif kind=="statement":
        draw_blocks([(k["head"],F(AB,96),fg,102,40),(k["body"],F(IN,44),(217,212,199),58,0)])
    elif kind=="point":
        draw_blocks([(k["num"],F(AB,160),ACC,170,20),(k["head"],F(AB,84),fg,90,36),(k["body"],F(IN,42),fg,57,0)])
    elif kind=="cta":
        draw_blocks([(k["head"],F(AB,100),fg,106,48),("Save this for the day you need it.",F(IN,40),fg,54,14),("Follow "+HANDLE+" for a daily reset.",F(INB,40),fg,54,0)],top=330)
        d.rounded_rectangle((96,H-88-230,W-96,H-88),28,fill=INK)
        b1,b2,b3=k.get("box",("NEW EVERY DAY","One small reset, three times a day.","→ Follow "+HANDLE))
        d.text((148,H-88-230+44),b1,font=F(INB,28),fill=ACC2)
        d.text((148,H-88-230+92),b2,font=F(INB,46),fill=CREAM)
        d.text((148,H-88-230+148),b3,font=F(INB,46),fill=CREAM)
    if kind!="cta":
        lab="Swipe"; f=F(INB,32); aw=56
        x=W-96-aw; y=H-88-32
        d.line((x,y+16,x+50,y+16),fill=ACC if bg==CREAM else ACC2,width=4); d.line((x+38,y+4,x+50,y+16,x+38,y+28),fill=ACC if bg==CREAM else ACC2,width=4,joint="curve")
        d.text((x-20-f.getlength(lab),y-4),lab,font=f,fill=ACC if bg==CREAM else ACC2)
    img.save(path,quality=95)
