# usage: test_reel.py A.png B.png out.mp4 episode brief
import sys, os, subprocess, random, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A,Bp,OUT,EP,BRIEF=sys.argv[1:6]
W,H=1080,1920; FPS=30; T=15
F='/usr/share/fonts/opentype/inter/'
fb=lambda s: ImageFont.truetype(F+'InterDisplay-Bold.otf',s)
fm=lambda s: ImageFont.truetype(F+'Inter-Medium.otf',s) if os.path.exists(F+'Inter-Medium.otf') else ImageFont.truetype(F+'Inter-Regular.otf',s)
mono=lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',s)
BG=(14,14,18); RED=(255,90,78); TEAL=(91,180,200); INK=(240,240,244); DIM=(140,140,150)
q=Image.new('RGB',(W//4,H//4),BG); d=ImageDraw.Draw(q)
d.ellipse((150,40,330,220),fill=(70,22,24)); d.ellipse((-60,330,140,520),fill=(14,48,58))
bg=q.filter(ImageFilter.GaussianBlur(28)).resize((W,H)); dd=ImageDraw.Draw(bg); random.seed(3)
for i in range(40):
    x,y=random.randrange(W),random.randrange(H); dd.rectangle((x,y,x+5,y+5),fill=random.choice([RED,TEAL,(80,80,90)]))
def card(p):
    im=Image.open(p).convert('RGB'); cw=440; ch=min(952,int(im.height*cw/im.width))
    im=im.resize((cw,int(im.height*cw/im.width))).crop((0,0,cw,ch))
    m=Image.new('L',(cw,ch),0); ImageDraw.Draw(m).rounded_rectangle((0,0,cw-1,ch-1),36,fill=255)
    out=Image.new('RGBA',(cw,ch),(0,0,0,0)); out.paste(im,(0,0),m); return out
cA,cB=card(A),card(Bp)
def ease(t): t=max(0,min(1,t)); return 1-(1-t)**3
def ct(d,y,s,f,fill,x=None):
    w=d.textlength(s,font=f); d.text(((W-w)/2 if x is None else x,y),s,font=f,fill=fill)
tmp=tempfile.mkdtemp()
for n in range(FPS*T):
    t=n/FPS; im=bg.copy(); d=ImageDraw.Draw(im)
    d.text((70,90),'@whatai.did',font=mono(30),fill=DIM); s=f'HUMAN OR AI? #{EP}'; d.text((W-70-d.textlength(s,font=mono(30)),90),s,font=mono(30),fill=DIM)
    d.rectangle((70,145,W-70,151),fill=(40,40,46)); d.rectangle((70,145,70+(W-140)*t/T,151),fill=RED)
    if t<2.4:
        a=ease(t/0.4); y=640+(1-a)*60
        ct(d,y-110,'■ ONE OF THESE IS AI',mono(34),RED)
        ct(d,y,'Human',fb(190),INK); ct(d,y+210,'or AI?',fb(190),RED if t>0.5 else INK)
        if t>1.0: ct(d,y+470,'Same brief. One designer. One AI.',fm(40),DIM)
    elif t<11.4:
        lt=t-2.4
        ct(d,215,'Brief: '+BRIEF,fm(36),INK)
        for c,lab,x0,dl,col in ((cA,'A',70,0,RED),(cB,'B',570,0.2,TEAL)):
            a=ease((lt-dl)/0.5); y=int(290+(1-a)*250)
            if a>0:
                z=1+0.04*max(0,min(1,(lt-1)/7)); cz=c.resize((int(c.width*z),int(c.height*z)))
                cz=cz.crop(((cz.width-c.width)//2,(cz.height-c.height)//2,(cz.width-c.width)//2+c.width,(cz.height-c.height)//2+c.height))
                im.paste(cz,(x0,y),cz)
                ly=y+c.height+24; d.rounded_rectangle((x0+175,ly,x0+265,ly+90),22,fill=col)
                ct(d,ly+4,lab,fb(70),BG,x=x0+220-d.textlength(lab,font=fb(70))/2)
        if lt>2.0:
            sec=max(1,6-int(lt-2.0)); ct(d,1520,f'Decide in {sec}…',fb(60),INK)
            ct(d,1600,'Spacing. Copy. Data. Edge cases.',fm(36),DIM)
    else:
        lt=t-11.4
        ct(d,560,'Comment',fb(120),INK)
        d.rounded_rectangle((300,720,480,900),40,fill=RED); ct(d,735,'A',fb(140),BG,x=390-d.textlength('A',font=fb(140))/2)
        ct(d,770,'or',fb(70),DIM)
        d.rounded_rectangle((600,720,780,900),40,fill=TEAL); ct(d,735,'B',fb(140),BG,x=690-d.textlength('B',font=fb(140))/2)
        ct(d,1010,'Answer tomorrow, 18:00',fm(46),INK)
        if lt>1.2: ct(d,1150,'Send this to a designer',fm(42),DIM); ct(d,1210,'who thinks they can tell.',fm(42),DIM)
    im.save(f'{tmp}/{n:04d}.jpg',quality=90)
subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-i',f'{tmp}/%04d.jpg','-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-shortest','-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-c:a','aac','-movflags','+faststart',OUT],check=True)
