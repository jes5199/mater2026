import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
OUT="/home/jes/mater2026/coin_emboss"
src="/home/jes/.claude/channels/telegram/inbox/1784011591713-AQADdA1rG_XnsEZ-.jpg"

# --- same line-art extraction + halfway centering as build_coins.py ---
a=np.asarray(Image.open(src).convert("RGB")).astype(float)
lum=0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]; mx=a.max(2); mn=a.min(2)
leaf=ndi.binary_fill_holes(~((lum>225)&((mx-mn)<28)))
lbl,n=ndi.label(leaf); sz=ndi.sum(np.ones_like(lbl),lbl,range(1,n+1)); leaf=np.isin(lbl,1+np.where(sz>2000)[0])
def disk(r):
    r=int(max(1,round(r))); y,x=np.ogrid[-r:r+1,-r:r+1]; return x*x+y*y<=r*r
bh=ndi.grey_closing(lum,footprint=disk(11))-lum
lines=((bh>22)&leaf)|(leaf&~ndi.binary_erosion(leaf,disk(5)))|((lum<45)&leaf)
lines=ndi.binary_opening(ndi.binary_closing(lines,disk(2)),disk(1))
lbl,n=ndi.label(lines); sz=ndi.sum(np.ones_like(lbl),lbl,range(1,n+1)); lines=np.isin(lbl,1+np.where(sz>40)[0])
rows=np.where(leaf.any(1))[0]; cols=np.where(leaf.any(0))[0]; r0,r1,c0,c1=rows[0],rows[-1],cols[0],cols[-1]
crop=lambda m:m[r0:r1+1,c0:c1+1]; h,w=crop(leaf).shape
S=900; frac=0.72; scl=frac*S/max(h,w); newh,neww=int(round(h*scl)),int(round(w*scl))
rs=lambda m:np.asarray(Image.fromarray(crop(m).astype(np.uint8)*255).resize((neww,newh),Image.NEAREST))>127
lr,ll=rs(leaf),rs(lines)
cy,cx=ndi.center_of_mass(lr)
oy0,ox0=(S-newh)//2,(S-neww)//2; oyc,oxc=S/2-cy,S/2-cx
oy=int(round(oy0+0.5*(oyc-oy0))); ox=int(round(ox0+0.5*(oxc-ox0)))
def place(m):
    c=np.zeros((S,S),bool); ay,ax=max(0,oy),max(0,ox); my,mx=max(0,-oy),max(0,-ox)
    hh=min(newh-my,S-ay); ww=min(neww-mx,S-ax); c[ay:ay+hh,ax:ax+ww]=m[my:my+hh,mx:mx+ww]; return c
leafM=place(lr); linesM=place(ll)
# slight thickening of the line-art for a bold emblem vein weight
linesM=ndi.binary_dilation(linesM,disk(2)) & ndi.binary_dilation(leafM,disk(3))

# emblem ring (gray), proportioned like the reference emblem
yy,xx=np.mgrid[0:S,0:S]; cc=(S-1)/2; rr=np.hypot(xx-cc,yy-cc)
ring=(rr<=0.475*S)&(rr>=0.405*S)

# palette from the reference emblem
BG=(233,232,228); RING=(128,129,126); LEAF=(151,186,120); VEIN=(48,86,48)

def render(leafm,linem,name):
    img=np.zeros((S,S,3),np.uint8); img[:]=BG
    img[ring]=RING
    img[leafm]=LEAF
    img[linem]=VEIN
    im=Image.fromarray(img).filter(ImageFilter.SMOOTH).resize((520,520),Image.LANCZOS)
    im.save(f"{OUT}/{name}")
    print("wrote",name)

render(leafM,linesM,"coin_20mm_definitive_emblem_front.png")
render(np.fliplr(leafM),np.fliplr(linesM),"coin_20mm_definitive_emblem_back.png")
