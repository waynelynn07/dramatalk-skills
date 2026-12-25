"""Deterministic layout for approved stills. Requires Pillow."""
import argparse
from pathlib import Path
from io import BytesIO
from PIL import Image, ImageOps

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
BOX = {'B':(16,24,214,117),'C':(16,0,237,153),'M':(45,0,160,160),
       'N':(33,58,180,44),'G':(14,30,559,551)}
L = Image.Resampling.LANCZOS

def crop(im,size,focus):
    w,h=size
    ratio=min(im.width/w,im.height/h)
    sw,sh=w*ratio,h*ratio
    x=max(0,min(im.width-sw,focus[0]*im.width-sw/2))
    y=max(0,min(im.height-sh,focus[1]*im.height-sh/2))
    return im.convert('RGB').resize(size,L,box=(x,y,min(im.width,x+sw),min(im.height,y+sh)))

def card(code,src,focus):
    ref=Image.open(ASSETS/('W_Event_Reference.png' if code=='W' else 'E_Reference.png')).convert('RGBA')
    x,y,w,h,r=(59,14,132,132,20) if code=='W' else (15,13,221,134,22)
    art=crop(src,(w,h),focus)
    result=Image.new('RGB',ref.size,(255,196,99))
    result.paste(art,(x,y))
    for j in range(h):
        for i in range(w):
            dx=max(0,abs(i+.5-w/2)-w/2+r)
            dy=max(0,abs(j+.5-h/2)-h/2+r)
            depth=r-(dx*dx+dy*dy)**.5
            xy=(i+x,j+y)
            if code=='W':
                # Keep metallic rim and highlights, discard old scene.
                weight=min(1,max(0,2.25-depth))
                color=ref.getpixel(xy)[:3]
                if color[2]>color[0]+20:color=(255,208,88)
            else:
                weight=.7*2.71828**(-max(depth,0)/1.45)
                color=(255,191,95)
            if weight>.001:
                result.putpixel(xy,tuple(round(a*(1-weight)+b*weight) for a,b in zip(art.getpixel((i,j)),color)))
    if code=='W':
        for j in range(ref.height):
            for i in range(ref.width):
                if not (x<=i<x+w and y<=j<y+h):
                    result.putpixel((i,j),ref.getpixel((i,j))[:3])
    result.putalpha(ref.getchannel('A'))
    return result

def icon(code,im):
    alpha=im.getchannel('A')
    if alpha.getextrema()[0]!=0 or not alpha.getbbox():
        raise ValueError('需要有透明背景和可见内容的素材')
    size={'C':(270,172),'G':(600,600)}.get(code,(250,160))
    out=Image.new('RGBA',size)
    x,y,w,h=BOX[code]
    art=im.crop(alpha.getbbox())
    scale=min(w/art.width,h/art.height)
    if code=='G':
        core=art.getchannel('A').point(lambda a:255 if a>=250 else 0).getbbox()
        if core:
            a,b,c,d=core
            scale=min(scale,510/max(c-a,d-b))
    art=art.resize(tuple(max(1,round(n*scale)) for n in art.size),L)
    out.paste(art,(x+(w-art.width)//2,y+(h-art.height)//2))
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument('code',type=str.upper,choices=list('WEBCMNG'))
    p.add_argument('source',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--focus',nargs=2,type=float,default=(.5,.5))
    p.add_argument('--event-focus',nargs=2,type=float)
    a=p.parse_args()
    if not all(0<=n<=1 for n in [*a.focus,*(a.event_focus or [])]):p.error('焦点范围 0 到 1')
    im=ImageOps.exif_transpose(Image.open(a.source)).convert('RGBA')
    k=a.code
    if k in 'WE':
        if im.getchannel('A').getextrema()[0]<255:p.error('需要无透明空缺的完整场景')
        outputs={'Store.png' if k=='E' else 'Event.png':card(k,im,a.event_focus if k=='W' and a.event_focus else a.focus)}
        if k=='W':outputs['Store.jpg']=crop(im,(328,460),a.focus)
    else:outputs={k+'.png':icon(k,im)}
    files={}
    for suffix,pic in outputs.items():
        path=a.output/(a.source.stem+'_'+suffix)
        if path.exists():p.error('文件已存在 '+str(path))
        jpg=suffix.endswith('jpg')
        if jpg:
            for q in range(95,69,-3):
                buf=BytesIO()
                pic.save(buf,'JPEG',quality=q,progressive=True,optimize=True,subsampling=0)
                if buf.tell()<=150000:break
        else:
            buf=BytesIO()
            pic.save(buf,'PNG',optimize=True)
        data=buf.getvalue()
        with Image.open(BytesIO(data)) as check:
            check.load()
            if check.size!=pic.size or check.mode!=pic.mode:raise ValueError(path)
            if not jpg and check.getchannel('A').tobytes()!=pic.getchannel('A').tobytes():raise ValueError(path)
        files[path]=data
    a.output.mkdir(parents=True,exist_ok=True)
    for path,data in files.items():
        with path.open('xb') as f:f.write(data)
        print(path,len(data),'超过建议大小' if k in 'WE' and len(data)>(150000 if path.suffix=='.jpg' else 100000) else '')
if __name__=='__main__':main()

