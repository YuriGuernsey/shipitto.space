import numpy as np, subprocess
from PIL import Image
tc=np.asarray(Image.open('tc.png')).astype(np.float32)
nd=np.asarray(Image.open('ndvi.png')).astype(np.float32)
cl=np.asarray(Image.open('cloud.png')).astype(np.float32)/255
H,W=tc.shape[:2]; w,h=1600,900; F=360; fps=30
cw,chh=1900,1069
cx0,cy0=985,735
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-c:v','libx264','-preset','veryfast','-crf','26','-pix_fmt','yuv420p','-movflags','+faststart','-an','../media/hero.mp4'],stdin=subprocess.PIPE)
xs=np.arange(w)[None,:,None].astype(np.float32)
def smooth(a,b,f):
    t=np.clip((f-a)/(b-a),0,1); return t*t*(3-2*t)
for f in range(F):
    th=2*np.pi*f/F
    cx=int(cx0+30*np.cos(th)); cy=int(cy0+60*np.sin(th))
    x0,y0=cx-cw//2,cy-chh//2
    A=np.asarray(Image.fromarray(tc[y0:y0+chh,x0:x0+cw].astype(np.uint8)).resize((w,h),Image.BILINEAR)).astype(np.float32); B=np.asarray(Image.fromarray(nd[y0:y0+chh,x0:x0+cw].astype(np.uint8)).resize((w,h),Image.BILINEAR)).astype(np.float32)
    # sweeps
    s1=smooth(40,170,f); s2=smooth(220,350,f)
    if f<200: pos=s1*(w+160)-80; left,right=B,A; active=0<s1<1
    else: pos=s2*(w+160)-80; left,right=A,B; active=0<s2<1
    m=np.clip((pos-xs)/6+0.5,0,1)
    img=left*m+right*(1-m)
    if active:
        d=np.abs(xs-pos)
        img=img+np.array([255,106,43],np.float32)*(np.exp(-d/2.2)*0.9+np.exp(-d/40)*0.12)
    # clouds + shadows (circular drift, loops)
    ox=int(700+260*np.cos(th+1)); oy=int(300+120*np.sin(th+1))
    c=cl[oy:oy+h,ox:ox+w,None]*.75; sh=cl[oy+24:oy+24+h,ox+36:ox+36+w,None]*.75
    img=img*(1-sh*0.22); img=img*(1-c*0.6)+245*c*0.6
    # vignette for text legibility
    if f==0:
        yy,xx=np.mgrid[0:h,0:w]; vg=(1-0.35*((xx/w-0.5)**2+(yy/h-0.55)**2)*2)[...,None].astype(np.float32)
    img=np.clip(img*vg,0,255).astype(np.uint8)
    if f==0: Image.fromarray(img).save('../media/hero-poster.jpg',quality=82)
    if f==120: Image.fromarray(img).save('prev_vid.jpg',quality=82)
    p.stdin.write(img.tobytes())
p.stdin.close(); p.wait(); print('ok')
