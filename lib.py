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

# ---------- original background music (copyright-free, generated) ----------
def make_music(path, seconds, seed=0, sr=44100):
    import numpy as np, wave
    rng=np.random.default_rng(seed)
    keys=[0,2,3,5,7,8,10]; root=48+int(rng.choice(keys))       # C3..Bb3
    bpm=float(rng.choice([72,76,80,84])); beat=60/bpm
    progs=[[0,9,5,7],[0,7,9,5],[9,5,0,7],[0,5,9,7]]
    prog=progs[int(rng.integers(len(progs)))]
    quality={0:[0,4,7,11],5:[0,4,7,11],7:[0,4,7,9],9:[0,3,7,10]}
    n=int(seconds*sr); t=np.arange(n)/sr; out=np.zeros(n)
    bar=beat*4
    def note(f,start,dur,amp,kind="pad"):
        s=int(start*sr); e=min(n,int((start+dur)*sr))
        if s>=n: return
        tt=np.arange(e-s)/sr
        if kind=="pad":
            w=0.6*np.sin(2*np.pi*f*tt)+0.25*np.sin(2*np.pi*2*f*tt+0.3)+0.1*np.sin(2*np.pi*3*f*tt)
            env=np.minimum(1,tt/0.6)*np.minimum(1,(dur-tt)/0.8)
        else:
            w=np.sin(2*np.pi*f*tt)*np.exp(-tt*3.5); env=np.minimum(1,tt/0.005)
        out[s:e]+=amp*w*np.clip(env,0,1)
    mf=lambda m:440*2**((m-69)/12)
    k=0; st=0.0
    while st<seconds:
        deg=prog[k%4]; ch=[root+deg+q for q in quality[deg]]
        for m in ch: note(mf(m),st,bar+0.4,0.06)
        note(mf(root+deg-12),st,bar,0.09)
        for b in range(8):                                   # soft plucked melody
            if rng.random()<0.55: note(mf(ch[int(rng.integers(4))]+12),st+b*beat/2,beat*1.5,0.05,"pluck")
        for b in range(4):                                   # soft kick
            s=int((st+b*beat)*sr); L=int(0.18*sr)
            if s+L<n:
                tt=np.arange(L)/sr; out[s:s+L]+=0.22*np.sin(2*np.pi*(50+70*np.exp(-tt*30))*tt)*np.exp(-tt*18)
        st+=bar; k+=1
    # gentle low-pass + fades
    a=0.18; y=np.zeros(n); acc=0.0
    for i in range(n): acc+=a*(out[i]-acc); y[i]=acc
    y*=np.minimum(1,t/1.0)*np.minimum(1,(seconds-t)/1.5)
    y=y/ (np.abs(y).max()+1e-9)*0.5
    d=(y*32767).astype(np.int16); st2=np.stack([d,d],1)
    with wave.open(path,"wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(st2.tobytes())
def add_music(mp4, seed=0):
    import subprocess, json
    dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",mp4],capture_output=True,text=True).stdout)
    wav=mp4[:-4]+".wav"; make_music(wav,dur,seed)
    tmp=mp4[:-4]+".m.tmp.mp4"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",mp4,"-i",wav,"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",tmp],check=True)
    import os; os.replace(tmp,mp4); os.remove(wav)
# ---------- daily Story (1080x1920 JPG pointing to the day's carousel) ----------
def story(path, headline):
    W,H=1080,1920; img=Image.new("RGB",(W,H),INK); d=ImageDraw.Draw(img)
    d.text((100,250),HANDLE,font=F(IN,36),fill=CREAM)
    d.text((100,640),"NEW POST",font=F(INB,40),fill=ACC2)
    items,h=layout([(headline,F(AB,104),CREAM,112,0)])
    for w,font,color,x,y,i in items: d.text((x,720+y),w,font=font,fill=color)
    d.rounded_rectangle((100,1330,W-100,1470),28,fill=ACC2)
    tx="Tap our profile to read it"; f=F(INB,44)
    d.text(((W-f.getlength(tx))/2,1374),tx,font=f,fill=INK)
    img.save(path,quality=92)
