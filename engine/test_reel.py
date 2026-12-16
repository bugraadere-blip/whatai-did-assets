# usage: test_reel.py A.png B.png out.mp4 episode brief [answer_when, default 'in 2 days']
import sys, os, subprocess, random, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A,Bp,OUT,EP,BRIEF=sys.argv[1:6]; WHEN=sys.argv[6] if len(sys.argv)>6 else 'in 2 days'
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
T=10
for n in range(FPS*T):
    t=n/FPS; im=bg.copy(); d=ImageDraw.Draw(im)
    d.text((70,80),'@whatai.did',font=mono(28),fill=DIM); s=f'HUMAN OR AI? #{EP}'; d.text((W-70-d.textlength(s,font=mono(28)),80),s,font=mono(28),fill=DIM)
    d.rectangle((70,128,W-70,133),fill=(40,40,46)); d.rectangle((70,128,70+(W-140)*t/T,133),fill=RED)
    # question always on screen from frame 1
    ct(d,165,'Which one is AI?',fb(92),INK)
    ct(d,275,'Brief: '+BRIEF,fm(34),DIM)
    for c,lab,x0,col in ((cA,'A',70,RED),(cB,'B',570,TEAL)):
        z=1+0.05*min(1,t/8); cz=c.resize((int(c.width*z),int(c.height*z)))
        cz=cz.crop(((cz.width-c.width)//2,(cz.height-c.height)//2,(cz.width-c.width)//2+c.width,(cz.height-c.height)//2+c.height))
        y=345; im.paste(cz,(x0,y),cz)
        ly=y+c.height+22; d.rounded_rectangle((x0+175,ly,x0+265,ly+90),22,fill=col)
        ct(d,ly+4,lab,fb(70),BG,x=x0+220-d.textlength(lab,font=fb(70))/2)
    yb=345+max(cA.height,cB.height)+140
    if t<6.5:
        ct(d,yb,'One designer. One AI. Same brief.',fm(40),INK)
        if t>2.5: ct(d,yb+62,'Comment A or B',fb(52),RED)
    else:
        ct(d,yb,'Comment A or B · answer '+WHEN,fm(40),INK)
        ct(d,yb+62,'Send to a designer who can tell',fb(48),RED)
    im.save(f'{tmp}/{n:04d}.jpg',quality=90)
subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-i',f'{tmp}/%04d.jpg','-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-shortest','-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-c:a','aac','-movflags','+faststart',OUT],check=True)
