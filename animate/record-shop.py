import cv2, numpy as np, subprocess, math, sys
HERE=__import__('os').path.dirname(__import__('os').path.abspath(__file__))
R,OUT=HERE+'/originals',HERE+'/../backgrounds'
base=cv2.imread(f'{R}/2-record-shop.jpg'); H,W=base.shape[:2]
OW,OH,FPS,LOOP=1920,1080,24,8

def mask(pts,blur):
    m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array(pts)],255,cv2.LINE_AA)
    return cv2.GaussianBlur(m,(0,0),blur)
def ell(c,a,blur):
    m=np.zeros((H,W),np.uint8); cv2.ellipse(m,c,a,0,0,360,255,-1,cv2.LINE_AA)
    return cv2.GaussianBlur(m,(0,0),blur)
def tint(m,bgr):
    return cv2.merge([cv2.convertScaleAbs(m,alpha=v/255) for v in bgr])

# neon: only the bright tubes glow
sign=mask([(1392,232),(1868,2),(1882,240),(1402,442)],3)
gray=cv2.cvtColor(base,cv2.COLOR_BGR2GRAY)
tubes=cv2.bitwise_and(sign,cv2.threshold(gray,120,255,cv2.THRESH_BINARY)[1])
neon=cv2.add(tint(cv2.GaussianBlur(tubes,(0,0),7),(150,205,235)),tint(cv2.GaussianBlur(tubes,(0,0),28),(110,170,215)))
shop=cv2.add(tint(mask([(1505,520),(1698,515),(1700,840),(1505,835)],40),(30,52,70)),
             tint(mask([(1738,480),(1912,470),(1915,1120),(1738,1070)],50),(30,52,70)))
lantern=tint(ell((1374,665),(75,110),38),(60,120,165))
street=tint(ell((640,295),(75,45),30),(120,150,165))
# rain stays off the umbrella and the girl
keep=cv2.bitwise_not(mask([(570,680),(700,420),(850,300),(1000,275),(1200,300),(1355,372),(1200,520),(1125,640),(1160,850),(1215,940),(1150,1449),(740,1449),(730,1060),(790,800)],6))

rng=np.random.default_rng(7)
def layer(n,speed_k,length,val):
    return [(rng.uniform(0,W+200),rng.uniform(0,H+200),int(rng.integers(*speed_k)),rng.uniform(*length),int(rng.integers(*val))) for _ in range(n)]
far=layer(280,(8,11),(18,36),(35,70)); near=layer(70,(13,17),(45,80),(60,105))
splash=[(rng.uniform(150,2300),rng.uniform(1180,1440),rng.uniform(0,1),int(rng.integers(6,13))) for _ in range(55)]
def rain(t):
    m=np.zeros((H,W),np.uint8); S=H+200
    for drops,th in ((far,1),(near,2)):
        for x,y,k,l,v in drops:
            yy=(y+S*k*t/LOOP)%S-100; xx=(x-.12*yy)%(W+200)-100
            cv2.line(m,(int(xx*4),int(yy*4)),(int((xx-.12*l)*4),int((yy+l)*4)),v,th,cv2.LINE_AA,2)
    m=cv2.multiply(m,keep,scale=1/255)
    for x,y,ph,cyc in splash:
        p=(t/LOOP*cyc+ph)%1
        if p<.45: cv2.ellipse(m,(int(x),int(y)),(int(3+28*p),int(1+9*p)),0,0,360,int(100*(1-p/.45)),1,cv2.LINE_AA)
    return tint(m,(205,220,225))

def frame(t,full=False):
    img=base.copy()
    w=2*math.pi*t/LOOP
    for g,v in ((neon,.55+.12*math.sin(w*2)),(shop,.45+.1*math.sin(w*3+1)),
                (lantern,.55+.2*math.sin(w*2+2)),(street,.5+.12*math.sin(w*5))):
        img=cv2.add(img,cv2.convertScaleAbs(g,alpha=v))
    img=cv2.add(img,cv2.convertScaleAbs(rain(t),alpha=.8))
    return img if full else cv2.resize(img,(OW,OH),interpolation=cv2.INTER_AREA)

def encode(path,frames):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r',str(FPS),'-i','-',
        '-c:v','libx265','-preset','fast','-crf','28','-pix_fmt','yuv420p','-tag:v','hvc1','-x265-params','log-level=error','-an',path],stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(cv2.cvtColor(f,cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close(); assert p.wait()==0

encode(f'{OUT}/loops/2-record-shop.mp4',(frame(i/FPS) for i in range(LOOP*FPS)))
cv2.imwrite(f'{OUT}/2-record-shop.jpg',frame(0,True),[cv2.IMWRITE_JPEG_QUALITY,92])
