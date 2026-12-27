#!/usr/bin/env python3
"""Render intro and loop clips for the wallpapers (all but the record shop).
Usage: scenes.py <name|stills> ...   Needs numpy, OpenCV and ffmpeg."""
import cv2, numpy as np, subprocess, math, sys, os
ROOT=os.path.dirname(os.path.abspath(__file__))+'/../backgrounds'
OW,OH,FPS,LOOP,INTRO=1920,1080,24,8,2.5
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
def glow(c,axes,col=WARM,level=.55,swing=.25,cyc=3,flick=()):
    def make(base):
        ax,ay=axes; pad=int(max(axes))
        w,h=2*(ax+pad),2*(ay+pad); m=np.zeros((h,w),np.uint8)
        cv2.ellipse(m,(w//2,h//2),(ax,ay),0,0,360,255,-1,cv2.LINE_AA)
        m=cv2.GaussianBlur(m,(0,0),max(axes)*.35); patch=tint(m,col)
        def f(img,t,p):
            v=level+swing*(.6*math.sin(TAU*cyc*t/LOOP)+.4*math.sin(TAU*(cyc*2+1)*t/LOOP+1))
            for at in flick:
                i=int((t-at)*FPS)
                if 0<=i<5: v*=(.25,.9,.3,.6,1)[i]
            add_at(img,cv2.convertScaleAbs(patch,alpha=max(v,0)*p),c[0]-w//2,c[1]-h//2)
        return f
    return make

def twinkle(pts,thresh=110,groups=6,boost=110,dim=60,seed=1,exclude=None):
    """Lit pixels inside a region brighten and dim in random groups."""
    def make(base):
        gray=cv2.cvtColor(base,cv2.COLOR_BGR2GRAY)
        region=poly(gray.shape,pts)
        if exclude is not None: region[poly(gray.shape,exclude)>0]=0
        # local contrast picks out lights and stars, not pale walls
        hat=cv2.morphologyEx(gray,cv2.MORPH_TOPHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)))
        lit=((gray>thresh)&(hat>35)&(region>0)).astype(np.uint8)
        n,lab,st,_=cv2.connectedComponentsWithStats(lit,8)
        rng=np.random.default_rng(seed); g=rng.integers(0,groups*3,n); g[0]=-1
        g[st[:,cv2.CC_STAT_AREA]>900]=-1
        x,y,w,h=cv2.boundingRect(np.array(pts))
        x,y=max(x-20,0),max(y-20,0); w=min(w+40,gray.shape[1]-x); h=min(h+40,gray.shape[0]-y)
        sub=g[lab[y:y+h,x:x+w]]
        layers=[]
        for i in range(groups):
            m=((sub==i)*255).astype(np.uint8)
            halo=cv2.add(m,cv2.convertScaleAbs(cv2.GaussianBlur(m,(0,0),5),alpha=2.2))
            layers.append((tint(halo,PALE),tint(cv2.GaussianBlur(m,(0,0),1),(255,255,255)),int(rng.integers(1,5)),rng.uniform(0,TAU)))
        def f(img,t,p):
            for bright,core,cyc,ph in layers:
                s=math.sin(TAU*cyc*t/LOOP+ph)
                if s>0: add_at(img,cv2.convertScaleAbs(bright,alpha=s*boost/200*p),x,y)
                else: add_at(img,cv2.convertScaleAbs(core,alpha=-s*dim/255),x,y,sub=True)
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

def sheen(c,axes,angle=0,cyc=4,strength=60):
    """Two light wedges travelling round a record, so it reads as spinning."""
    def make(base):
        r=200; yy,xx=np.mgrid[-r:r,-r:r].astype(np.float32)
        d=np.hypot(xx,yy)/r; a=np.arctan2(yy,xx)
        band=np.clip((d-.36)*12,0,1)*np.clip((.97-d)*12,0,1)
        grooves=.75+.25*np.sin(d*90)
        tex=(np.clip(np.cos(2*a),0,1)**6*band*grooves*255).astype(np.uint8)
        ax,ay=axes; side=int(max(axes))+4
        def f(img,t,p):
            turn=360*t/LOOP*cyc
            spun=cv2.warpAffine(tex,cv2.getRotationMatrix2D((r,r),-turn,1),(2*r,2*r))
            A=math.radians(angle); ca,sa=math.cos(A),math.sin(A)
            M=np.float32([[ca*ax/r,-sa*ay/r,0],[sa*ax/r,ca*ay/r,0]])
            M[:,2]=np.float32([side,side])-M[:,:2]@np.float32([r,r])
            m=cv2.warpAffine(spun,M,(2*side,2*side))
            add_at(img,tint(m,(strength*.8,strength*.95,strength),p),c[0]-side,c[1]-side)
        return f
    return make

def reel(c,r,cyc=2):
    def make(base):
        x,y=c; crop=base[y-r:y+r,x-r:x+r].copy()
        m=np.zeros((2*r,2*r),np.float32); cv2.circle(m,(r,r),r-3,1,-1,cv2.LINE_AA)
        m=cv2.GaussianBlur(m,(0,0),1)[...,None]
        def f(img,t,p):
            # three spokes: a third of a turn looks like the start again
            turn=cv2.getRotationMatrix2D((r-.5,r-.5),-120*(t/LOOP*cyc*6%1),1)
            spun=cv2.warpAffine(crop,turn,(2*r,2*r),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
            roi=img[y-r:y+r,x-r:x+r]
            roi[:]=(spun*m+roi*(1-m)).astype(np.uint8)
        return f
    return make

def thump(c,r,beats=16,amt=.045,phase=0.0):
    """A speaker cone pushing out on the beat."""
    def make(base):
        x,y=c; crop=base[y-r:y+r,x-r:x+r].copy()
        yy,xx=np.mgrid[0:2*r,0:2*r].astype(np.float32)
        dx,dy=xx-r,yy-r; fall=np.clip(1-np.hypot(dx,dy)/r,0,1)
        def f(img,t,p):
            b=(t/LOOP*beats+phase)%1
            k=amt*math.exp(-b*6)*p*3
            img[y-r:y+r,x-r:x+r]=cv2.remap(crop,xx-dx*fall*k,yy-dy*fall*k,cv2.INTER_LINEAR)
        return f
    return make

def sway(pts,amp=9,cyc=2):
    def make(base):
        x,y,w,h=cv2.boundingRect(np.array(pts))
        m=poly(base.shape[:2],pts,9)[y:y+h,x:x+w].astype(np.float32)/255
        crop=base[y:y+h,x:x+w].copy()
        yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
        hang=(yy/h)**1.3
        def f(img,t,p):
            dx=amp*hang*m*np.sin(TAU*cyc*t/LOOP-yy/110)
            img[y:y+h,x:x+w]=cv2.remap(crop,xx-dx.astype(np.float32),yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        return f
    return make

def rain(keep,n=(220,50),seed=7,only=None,minus=None):
    def make(base):
        H,W=base.shape[:2]; rng=np.random.default_rng(seed); S=H+200
        kp=cv2.bitwise_not(poly((H,W),keep,5)) if keep else None
        if only: kp=poly((H,W),only,4)
        if minus: kp=cv2.subtract(kp,poly((H,W),minus,4))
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

def rect(x0,y0,x1,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]

GIRL1=[(905,1449),(915,1100),(975,960),(970,790),(1065,700),(960,660),(985,590),(1050,590),(1040,420),(1100,270),(1330,155),(1500,215),(1585,330),(1545,470),(1640,650),(1530,700),(1625,900),(1665,1130),(1610,1449)]

SCENES={
 '1-rooftop-coffee':[
    twinkle(rect(0,250,2576,1449),thresh=130,groups=7,exclude=GIRL1),
    rain(GIRL1), steam(1155,770,h=230,w=30),
    *[glow(c,(9,9),(170,190,215),.6,.6,cyc) for c,cyc in (((522,270),4),((797,470),5),((1858,385),3),((1927,352),6))]],
 '3-hifi-collage':[
    *[thump(c,r,phase=ph) for c,r,ph in (((470,440),125,0),((2122,412),125,0),((462,1167),130,.5),((2122,1172),130,.5),((848,575),55,.25))],
    *[sheen(c,a,ang) for c,a,ang in (((1590,135),(108,55),8),((1545,1215),(140,72),10),((772,708),(122,55),14),((1885,790),(130,66),-20),((1815,490),(90,92),0),((525,35),(55,55),0))],
    *[twinkle(rect(*r),thresh=140,groups=3,boost=170,dim=110,seed=i) for i,r in enumerate(((530,340,750,640),(1780,330,2070,640),(490,960,720,1290),(1860,1000,2080,1290)))],
    glow((1290,640),(330,330),(55,85,105),.35,.2,8)],
 '4-window-sill':[
    twinkle(rect(1335,10,2560,500),thresh=75,groups=8,boost=200,dim=90),
    twinkle(rect(1340,500,2560,1440),thresh=140,groups=7,seed=2),
    sway([(1040,70),(1110,60),(1240,470),(1430,860),(1290,900),(1150,620)]),
    steam(737,1060), sheen((485,1187),(125,50),8),
    glow((640,420),(200,330),(40,65,85),.4,.15,2)],
 '5-tv-wink':[
    glow((945,620),(300,240),(45,65,80),.4,.2,9,flick=(2.0,5.4)),
    glow((1495,665),(75,50),WARM,.8,.15,2,flick=(6.2,)), \
    steam(1745,950,h=170),
    *[sheen(c,a,ang) for c,a,ang in (((428,183),(100,68),-28),((140,505),(140,85),28),((2130,245),(200,130),-28),((1320,1150),(135,52),3))],
    twinkle([(0,60),(2560,60),(2560,700),(1350,700),(1350,200),(600,200),(350,420),(0,420)],thresh=130,groups=6,boost=200,dim=100)],
 '6-attic-vinyl':[
    reel((522,363),72), reel((665,367),72),
    sheen((1822,925),(108,40),2), sheen((1592,634),(70,17),0,strength=45),
    twinkle([(1405,95),(1640,50),(1770,265),(1568,290)],thresh=60,groups=6,boost=230,dim=120),
    glow((488,663),(55,45),WARM,.85,.2,2,flick=(3.1,3.5))],
 '7-rooftop-walkman':[
    twinkle(rect(0,0,2560,330),thresh=65,groups=8,boost=220,dim=110,exclude=rect(780,40,1010,330)),
    twinkle(rect(1530,400,2570,700),thresh=110,groups=7,seed=2),
    twinkle(rect(0,320,330,700),thresh=110,groups=5,seed=3),
    glow((2090,328),(8,8),(120,150,230),.6,.6,6), steam(1050,1215,h=170,w=26),
    sheen((1488,825),(100,26),0)],
 '8-listening-bar':[
    glow((1097,213),(85,35),WARM,.8,.14,2,flick=(4.3,)),
    steam(1193,925), sheen((1442,1148),(232,86),0,cyc=4,strength=55),
    *[glow(c,(22,42),(40,110,215),.6,.35,cyc) for c,cyc in (((1830,745),3),((1893,765),4),((1938,792),5),((1986,785),3),((2047,755),4))],
    glow((498,372),(55,12),(60,90,120),.35,.15,3)],
}

# rain falls only on the dark pane: around the lamp, the cat and the girl
SCENES['9-study-desk']=[
    rain([],n=(520,130),only=[(490,0),(1750,0),(1750,185),(1600,172),(1495,235),(1470,290),(1350,285),(1245,325),(1180,420),(1085,560),(1100,645),(1190,660),(1240,760),(1195,830),(1215,915),(1130,915),(1100,870),(900,805),(840,690),(690,640),(490,690)],
         minus=[(500,0),(700,0),(760,110),(960,260),(975,345),(880,420),(640,475),(530,450),(505,330),(600,160),(500,120)]),
    glow((765,400),(190,70),PALE,.3,.1,2,flick=(5.2,)),
    glow((35,960),(60,170),(110,115,115),.25,.12,5)]

def build(name):
    base=cv2.imread(f'{ROOT}/{name}.jpg'); fx=[m(base) for m in SCENES[name]]
    def frame(t,power=None,dark=0.0):
        img=base.copy()
        if dark: img=cv2.convertScaleAbs(img,alpha=1-dark)
        for i,f in enumerate(fx): f(img,t,1.0 if power is None else power(i,len(fx)))
        return cv2.resize(img,(OW,OH),interpolation=cv2.INTER_AREA)
    return frame

def encode(path,frames):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r',str(FPS),'-i','-',
        '-c:v','libx265','-preset','fast','-crf','28','-pix_fmt','yuv420p','-tag:v','hvc1','-x265-params','log-level=error','-an',path],stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(cv2.cvtColor(f,cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); assert p.wait()==0

def intro(frame):
    for i in range(int(INTRO*FPS)):
        t=i/FPS
        def power(k,n):
            at=.6+1.6*k/n; d=int((t-at)*FPS)
            return 0 if d<0 else (1,0,.6,.2,1)[d] if d<5 else 1
        # the clock ends where the loop begins, so the two join
        yield frame((t-INTRO)%LOOP,power,.85*max(0,1-t/1.8)**2)

if __name__=='__main__':
    for name in sys.argv[1:] or SCENES:
        if name=='stills':
            for n in SCENES: cv2.imwrite(f'/tmp/{n}.jpg',cv2.resize(build(n)(.9),(1280,720)))
            continue
        frame=build(name)
        for kind,gen in (('loops',(frame(i/FPS) for i in range(LOOP*FPS))),('intros',intro(frame))):
            os.makedirs(f'{ROOT}/{kind}',exist_ok=True); encode(f'{ROOT}/{kind}/{name}.mp4',gen)
        print(name,'done',flush=True)
