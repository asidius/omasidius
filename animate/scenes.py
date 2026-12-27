#!/usr/bin/env python3
"""Render the wallpaper loops from originals/.
Each background jpg is written as the loop's first frame, so the still hands
over to the video without a jump.
Usage: scenes.py <name|stills> ...   Needs numpy, OpenCV and ffmpeg."""
import cv2, numpy as np, subprocess, math, sys, os
HERE=os.path.dirname(os.path.abspath(__file__))
SRC,ROOT=HERE+'/originals',HERE+'/../backgrounds'
OW,OH,FPS,LOOP=1920,1080,24,8
TAU=2*math.pi

def poly(shape,pts,blur=0):
    m=np.zeros(shape,np.uint8); cv2.fillPoly(m,[np.array(pts)],255,cv2.LINE_AA)
    return cv2.GaussianBlur(m,(0,0),blur) if blur else m

def add_at(img,patch,x,y,sub=False):
    """Add (or subtract) a colour patch at x,y, clipped to the frame."""
    h,w=patch.shape[:2]; H,W=img.shape[:2]
    x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if x0>=x1 or y0>=y1: return
    r=img[y0:y1,x0:x1]; p=patch[y0-y:y1-y,x0-x:x1-x]
    img[y0:y1,x0:x1]=cv2.subtract(r,p) if sub else cv2.add(r,p)

def tint(m,bgr,k=1.0):
    return cv2.merge([cv2.convertScaleAbs(m,alpha=max(0,v*k)/255) for v in bgr])

WARM=(70,140,195); PALE=(150,185,205)

# Each effect is built once from the still and returns f(img,t,power).
def glow(c,axes,col=WARM,level=.55,swing=.25,cyc=3):
    def make(base):
        ax,ay=axes; pad=int(max(axes))
        w,h=2*(ax+pad),2*(ay+pad); m=np.zeros((h,w),np.uint8)
        cv2.ellipse(m,(w//2,h//2),(ax,ay),0,0,360,255,-1,cv2.LINE_AA)
        m=cv2.GaussianBlur(m,(0,0),max(axes)*.35); patch=tint(m,col)
        def f(img,t,p):
            v=level+swing*(.6*math.sin(TAU*cyc*t/LOOP)+.4*math.sin(TAU*(cyc*2+1)*t/LOOP+1))
            add_at(img,cv2.convertScaleAbs(patch,alpha=max(v,0)*p),c[0]-w//2,c[1]-h//2)
        return f
    return make

def steam(x,y,h=190,w=34,strength=85,seed=3):
    def make(base):
        W,H=w*6,h+60; rng=np.random.default_rng(seed)
        ph=rng.uniform(0,TAU,3)
        def f(img,t,p):
            m=np.zeros((H,W),np.uint8)
            for k in range(3):
                for j in range(34):
                    u=(j/34+t/LOOP*3+k/3)%1
                    px=W/2+(k-1)*w*.35+math.sin(u*7+ph[k]-TAU*2*t/LOOP)*w*(.25+u)
                    py=H-20-u*h
                    cv2.circle(m,(int(px),int(py)),int(3+11*u),int(strength*math.sin(math.pi*u)*(1-.4*u)),-1,cv2.LINE_AA)
            m=cv2.GaussianBlur(m,(0,0),6)
            add_at(img,tint(m,(190,205,212),p),x-W//2,y-H+20)
        return f
    return make

def rain(keep,n=(220,50),seed=7,only=None,minus=None,also=None):
    def make(base):
        H,W=base.shape[:2]; rng=np.random.default_rng(seed); S=H+200
        kp=poly((H,W),only,4)
        for cut in (minus,also):
            if cut: kp=cv2.subtract(kp,poly((H,W),cut,4))
        def layer(n,k,l,v): return [(rng.uniform(0,W+200),rng.uniform(0,S),int(rng.integers(*k)),rng.uniform(*l),int(rng.integers(*v))) for _ in range(n)]
        layers=((layer(n[0],(8,11),(18,34),(30,60)),1),(layer(n[1],(13,17),(45,75),(55,95)),2))
        def f(img,t,p):
            m=np.zeros((H,W),np.uint8)
            for drops,th in layers:
                for x,y,k,l,v in drops:
                    yy=(y+S*k*t/LOOP)%S-100; xx=(x-.1*yy)%(W+200)-100
                    cv2.line(m,(int(xx*4),int(yy*4)),(int((xx-.1*l)*4),int((yy+l)*4)),v,th,cv2.LINE_AA,2)
            cv2.add(img,tint(cv2.multiply(m,kp,scale=1/255),(195,210,218),p),dst=img)
        return f
    return make

# Rain falls only on the dark pane: around the lamp, the cat and the girl.
PANE=[(490,0),(1728,0),(1728,918),(1130,918),(1085,885),(1040,860),(975,848),(920,836),(862,822),(840,795),(818,772),(842,748),(838,705),(820,655),(795,672),(770,702),(725,705),(702,685),(692,660),(650,652),(605,655),(575,632),(525,665),(515,710),(490,712)]
# the lamp's outline, traced on the art
LAMP=[(490,0),(680,0),(705,35),(752,95),(752,120),(712,135),(735,165),(770,205),(850,232),(930,250),(955,275),(975,330),(978,352),(940,375),(880,400),(780,445),(660,475),(570,475),(540,440),(518,385),(522,355),(600,275),(645,190),(640,145),(540,195),(490,215)]
GIRLS={
 '1-study-cat-ears':[(1025,215),(1130,240),(1195,262),(1240,232),(1320,205),(1375,212),(1490,96),(1528,165),(1550,270),(1580,300),(1630,228),(1670,265),(1625,300),(1670,310),(1705,375),(1760,440),(1780,500),(1780,960),(1130,960),(1080,930),(1030,890),(1055,830),(1095,780),(1005,780),(1070,720),(1080,650),(1055,600),(1058,545),(1020,550),(1000,525),(1040,470),(1010,425),(1020,400),(1075,400),(1085,380),(1055,330)],
 '2-study-ponytail':[(1475,235),(1520,190),(1580,172),(1650,200),(1700,260),(1745,340),(1765,400),(1760,470),(1720,520),(1670,560),(1645,610),(1670,645),(1725,670),(1760,710),(1780,730),(1780,960),(1310,960),(1260,900),(1205,865),(1192,835),(1208,790),(1240,775),(1228,740),(1242,690),(1185,630),(1140,635),(1085,620),(1078,560),(1110,470),(1160,400),(1195,385),(1245,315),(1330,287),(1400,275),(1475,282)],
 '3-study-beanie':[(1080,365),(1115,300),(1180,230),(1280,165),(1380,135),(1450,137),(1510,165),(1540,190),(1590,205),(1650,245),(1660,300),(1635,370),(1640,420),(1670,500),(1662,540),(1700,590),(1780,610),(1780,960),(1210,960),(1170,920),(1120,880),(1120,800),(1085,795),(1130,740),(1150,690),(1080,650),(1070,580),(1038,578),(1075,520),(1060,480),(1060,420)],
}
STEAMING=('1-study-cat-ears','3-study-beanie')

SCENES={name:[
    rain([],n=(520,130),only=PANE,minus=girl,also=LAMP),
    glow((765,400),(190,70),PALE,.3,.1,2),
    glow((35,960),(60,170),(110,115,115),.25,.12,5),
    *([steam(1060,1050,h=150,w=20,strength=70)] if name in STEAMING else [])]
    for name,girl in GIRLS.items()}

def build(name):
    base=cv2.imread(f'{SRC}/{name}.jpg'); fx=[m(base) for m in SCENES[name]]
    def frame(t,full=False):
        img=base.copy()
        for f in fx: f(img,t,1.0)
        return img if full else cv2.resize(img,(OW,OH),interpolation=cv2.INTER_AREA)
    return frame

def encode(path,frames):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r',str(FPS),'-i','-',
        '-c:v','libx265','-preset','fast','-crf','28','-pix_fmt','yuv420p','-tag:v','hvc1','-x265-params','log-level=error','-an',path],stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(cv2.cvtColor(f,cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); assert p.wait()==0

if __name__=='__main__':
    for name in sys.argv[1:] or SCENES:
        if name=='stills':
            for n in SCENES: cv2.imwrite(f'/tmp/{n}.jpg',cv2.resize(build(n)(.9),(1280,720)))
            continue
        frame=build(name)
        os.makedirs(f'{ROOT}/loops',exist_ok=True)
        encode(f'{ROOT}/loops/{name}.mp4',(frame(i/FPS) for i in range(LOOP*FPS)))
        cv2.imwrite(f'{ROOT}/{name}.jpg',frame(0,True),[cv2.IMWRITE_JPEG_QUALITY,92])
        print(name,'done',flush=True)
