import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
OUT="/home/jes/mater2026/coin_emboss"
src=f"{OUT}/source_leaf.jpg"

# ============ BEAD VARIANT (accepted 2026-07-14) ============
# Ø3.35 twine through-hole ON THE STEM'S FITTED AXIS (not the coin centreline),
# biting half the border ring. Back motif = mirror ROTATED so the back stem's
# own axis also passes through the hole -> hole on the stem line on BOTH faces.
# This script re-derives everything from the source photo and bakes:
#   heightmap_back_20mm_bead.png  (160px back deboss map, mirrored+rotated)
#   coin_20mm_bead_whatprints_front/back.png (green/gray, hole drawn in)

# --- identical mask pipeline + halfway centering as build_coins.py (S=520) ---
a_=np.asarray(Image.open(src).convert("RGB")).astype(float)
lum=0.299*a_[...,0]+0.587*a_[...,1]+0.114*a_[...,2]; mx=a_.max(2); mn=a_.min(2)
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
S=520; frac=0.72; scl=frac*S/max(h,w); newh,neww=int(round(h*scl)),int(round(w*scl))
rs=lambda m:np.asarray(Image.fromarray(crop(m).astype(np.uint8)*255).resize((neww,newh),Image.NEAREST))>127
lr,ll=rs(leaf),rs(lines)
cy,cx=ndi.center_of_mass(lr); oy0,ox0=(S-newh)//2,(S-neww)//2; oyc,oxc=S/2-cy,S/2-cx
oy=int(round(oy0+0.5*(oyc-oy0))); ox=int(round(ox0+0.5*(oxc-ox0)))
def place(m):
    c=np.zeros((S,S),bool); ay,ax=max(0,oy),max(0,ox); my,mxx=max(0,-oy),max(0,-ox)
    hh=min(newh-my,S-ay); ww=min(neww-mxx,S-ax); c[ay:ay+hh,ax:ax+ww]=m[my:my+hh,mxx:mxx+ww]; return c
leafM=place(lr); linesM=place(ll)
lbl,n=ndi.label(linesM); sz=ndi.sum(np.ones_like(lbl),lbl,range(1,n+1)); linesM=np.isin(lbl,1+np.where(sz>=25)[0])

px=20/S; cc=(S-1)/2
def trace_axis(lm):
    """trace the petiole (stem) run from the leaf top down to the leaflet
    junction; fit its implied axis x = a*y + b in mm (total least squares)."""
    pts=[]; prev=None
    for row in range(np.where(lm.any(1))[0][0],S):
        c=np.where(lm[row])[0]
        if len(c)==0: break
        b_=np.where(np.diff(c)>1)[0]; runs=[]; s=0
        for e in list(b_)+[len(c)-1]: runs.append((c[s],c[e])); s=e+1
        r_=min(runs,key=lambda t:t[1]-t[0]) if prev is None else \
           min(runs,key=lambda t:abs((t[0]+t[1])/2-prev))
        if r_[1]-r_[0]+1>30: break                 # merged into the leaflets
        prev=(r_[0]+r_[1])/2; pts.append((row,prev))
    xs=np.array([(c-cc)*px for _,c in pts]); ys=np.array([(cc-r)*px for r,_ in pts])
    mu=(xs.mean(),ys.mean())
    _,_,vt=np.linalg.svd(np.stack([xs-mu[0],ys-mu[1]],1),full_matrices=False)
    v=vt[0] if vt[0][1]>0 else -vt[0]
    a=v[0]/v[1]; return a,mu[0]-a*mu[1]

# --- front stem axis + hole on it, outer edge halfway into the border ring ---
a,b=trace_axis(leafM)
R=10.0; RIM_MARGIN=0.6; RIM_W=1.3
reach=R-RIM_MARGIN-RIM_W/2                        # hole max radial extent 8.75mm
DIA=3.35; rho=reach-DIA/2
A=1+a*a; B=2*a*b; C=b*b-rho*rho
hy=(-B+np.sqrt(B*B-4*A*C))/(2*A); hx=a*hy+b       # centre on the axis, |c|=rho
print(f"front axis x={a:+.4f}*y{b:+.3f} (lean {np.degrees(np.arctan(a)):+.2f}deg); hole ({hx:+.3f},{hy:.3f}) dia {DIA}")

# --- back rotation: spin the mirrored motif until ITS stem axis hits the hole ---
rot=lambda m,t:ndi.rotate(m.astype(float),t,reshape=False,order=1)>0.5
leafB0=np.fliplr(leafM)
err=lambda t:abs(hx-(lambda ab:(ab[0]*hy+ab[1]))(trace_axis(rot(leafB0,t))))/1
best=min(np.arange(-14,14.1,1.0),key=lambda t:err(t))
lo,hi=best-1.2,best+1.2
for _ in range(30):
    t1,t2=lo+(hi-lo)*0.382,lo+(hi-lo)*0.618
    if err(t1)<err(t2): hi=t2
    else: lo=t1
theta=(lo+hi)/2
leafB=rot(leafB0,theta); linesB=rot(np.fliplr(linesM),theta)
a2,b2=trace_axis(leafB)
print(f"back rotation {theta:+.2f}deg; back axis lean {np.degrees(np.arctan(a2)):+.2f}deg, perp dist to hole {abs(hx-(a2*hy+b2))/np.hypot(a2,1)*1000:.0f}um")

# --- bake the 160px back deboss map (drawing grooves + border), pre-mirrored+rotated ---
r=max(0,int(round((0.5/px-4.0)/2)))               # print-res line width @20mm
yy,xx=np.mgrid[0:S,0:S]; rr=np.hypot(xx-cc,yy-cc)
rim_out=S/2-RIM_MARGIN/px; rim_in=rim_out-RIM_W/px
ring=(rr<=rim_out)&(rr>=rim_in)
Hb=np.zeros((S,S),np.uint8)
Hb[ndi.binary_dilation(linesB,disk(r))&leafB]=255
Hb[ring]=255
Image.fromarray(Hb).resize((160,160),Image.BILINEAR).save(f"{OUT}/heightmap_back_20mm_bead.png")
print("baked heightmap_back_20mm_bead.png")

# --- what-prints pair (accepted green/gray palette), hole drawn in ---
BG=(233,232,228); RING=(128,129,126); LEAF=(151,186,120); VEIN=(48,86,48)
def whatprints(lm,ln,name):
    veins=ndi.binary_dilation(ln,disk(r))&ndi.binary_erosion(lm,disk(r+2))
    lbl,n=ndi.label(veins); sz=ndi.sum(np.ones_like(lbl),lbl,range(1,n+1))
    veins=np.isin(lbl,1+np.where(sz>=(0.5/px)**2)[0])
    img=np.zeros((S,S,3),np.uint8); img[:]=BG
    img[ring]=RING; img[lm]=LEAF; img[veins]=VEIN
    P=1040; im=Image.fromarray(img).resize((P,P),Image.LANCZOS)
    d=ImageDraw.Draw(im); sc=P/S
    hxp,hyp=(cc+hx/px)*sc,(cc-hy/px)*sc; rp=DIA/2/px*sc
    d.ellipse([hxp-rp,hyp-rp,hxp+rp,hyp+rp],fill=(252,252,252),outline=(150,150,148),width=3)
    im.resize((520,520),Image.LANCZOS).save(f"{OUT}/{name}"); print("wrote",name)
whatprints(leafM,linesM,"coin_20mm_bead_whatprints_front.png")
whatprints(leafB,linesB,"coin_20mm_bead_whatprints_back.png")
