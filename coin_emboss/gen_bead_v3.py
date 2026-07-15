import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
OUT="/home/jes/mater2026/coin_emboss"
src=f"{OUT}/source_leaf.jpg"

# ============ BEAD v3 FAMILY (2026-07-15) ============
# v3 changes vs the original bead (gen_bead.py):
#  * border pushed to the coin edge: front raised ring 8.7..10.0mm (lip gone);
#    back engraved ring 8.7..9.6mm + 0.4mm flat LAND at the rim (clean
#    back-face-down print, no undercut lip)
#  * O2.50 hole on the stem's fitted axis, TANGENT to the border inner edge
#    (touches at r=8.7, zero bite); back motif mirror rotated so its stem axis
#    also passes through the hole
#  * STEM_TRIM: 0 = "stemin" (stem runs into the hole; ACCEPTED, committed
#    STL); 0.30 = trimmed sub-variant (stem ends ~0.21mm of baked relief short
#    of the hole — 0.30 design shrinks ~0.1mm in the 160px bilinear resample)
#  * BOLD: legibility fix after jes's first print (2026-07-15). The accepted
#    0.5mm/0.30mm-deep vein grooves slice to ~1 visible layer; BOLD makes them
#    0.62mm wide (2 nozzle lines) x 0.60mm deep (3 layers at 0.2mm) and widens
#    the back drawing to 0.62mm. Bakes the *_stemin_bold files.
STEM_TRIM=0.0
BOLD=True
VEIN_RB=6 if BOLD else None        # dilation radius: 6 -> 0.62mm strokes
GROOVE_D=0.60 if BOLD else 0.30    # front groove depth into the plateau
tag=("_stemin" if STEM_TRIM==0 else "")+("_bold" if BOLD else "")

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
    pts=[]; prev=None
    for row in range(np.where(lm.any(1))[0][0],S):
        c=np.where(lm[row])[0]
        if len(c)==0: break
        b_=np.where(np.diff(c)>1)[0]; runs=[]; s=0
        for e in list(b_)+[len(c)-1]: runs.append((c[s],c[e])); s=e+1
        r_=min(runs,key=lambda t:t[1]-t[0]) if prev is None else \
           min(runs,key=lambda t:abs((t[0]+t[1])/2-prev))
        if r_[1]-r_[0]+1>30: break
        prev=(r_[0]+r_[1])/2; pts.append((row,prev))
    xs=np.array([(c-cc)*px for _,c in pts]); ys=np.array([(cc-r)*px for r,_ in pts])
    mu=(xs.mean(),ys.mean())
    _,_,vt=np.linalg.svd(np.stack([xs-mu[0],ys-mu[1]],1),full_matrices=False)
    v=vt[0] if vt[0][1]>0 else -vt[0]
    a=v[0]/v[1]; return a,mu[0]-a*mu[1]

# --- hole: on the stem axis, tangent to the pushed-out border's inner edge ---
a,b=trace_axis(leafM)
RIM_W=1.3; rim_in=10.0-RIM_W                      # border outer edge = coin rim
DIA=2.5; rho=rim_in-DIA/2
A=1+a*a; B=2*a*b; C=b*b-rho*rho
hy=(-B+np.sqrt(B*B-4*A*C))/(2*A); hx=a*hy+b
print(f"front axis x={a:+.4f}*y{b:+.3f}; hole ({hx:+.3f},{hy:.3f}) dia {DIA} tangent to r={rim_in}")

# --- back rotation: mirrored motif spun until ITS stem axis hits the hole ---
rot=lambda m,t:ndi.rotate(m.astype(float),t,reshape=False,order=1)>0.5
leafB0=np.fliplr(leafM)
err=lambda t:(lambda ab:abs(hx-(ab[0]*hy+ab[1]))/np.hypot(ab[0],1))(trace_axis(rot(leafB0,t)))
best=min(np.arange(-14,14.1,1.0),key=err)
lo,hi=best-1.2,best+1.2
for _ in range(30):
    t1,t2=lo+(hi-lo)*0.382,lo+(hi-lo)*0.618
    if err(t1)<err(t2): hi=t2
    else: lo=t1
theta=(lo+hi)/2
leafB=rot(leafB0,theta); linesB=rot(np.fliplr(linesM),theta)
print(f"back rotation {theta:+.2f}deg; axis dist to hole {err(theta)*1000:.0f}um")

# --- optional stem trim (disc concentric with the hole) ---
if STEM_TRIM>0:
    yy_,xx_=np.mgrid[0:S,0:S]
    erase=np.hypot((xx_-cc)*px-hx,(cc-yy_)*px-hy)<DIA/2+STEM_TRIM
    for mk in (leafM,linesM,leafB,linesB): mk[erase]=False

# --- bake heightmaps (160px) ---
r=VEIN_RB if BOLD else max(0,int(round((0.5/px-4.0)/2)))
W=(4+2*r)*px                                       # resulting stroke width (mm)
yy,xx=np.mgrid[0:S,0:S]; rr=np.hypot(xx-cc,yy-cc)
ringF=rr>=rim_in/px                                # front: to the edge (scad trims)
ringB=(rr>=rim_in/px)&(rr<=(10.0-0.4)/px)          # back: 0.4mm land at the rim
FACE,PLATEAU,GROOVE,BORDER,TOT=2.40,0.40,GROOVE_D,0.45,2.85
gray=lambda mm_:np.uint8(np.clip(mm_/TOT*255,0,255))
MINSZ=(W/px)**2 if BOLD else (0.5/px)**2           # keeps non-bold byte-identical
def mkveins(lm,ln):
    v=ndi.binary_dilation(ln,disk(r))&ndi.binary_erosion(lm,disk(r+2))
    lbl,n=ndi.label(v); sz=ndi.sum(np.ones_like(lbl),lbl,range(1,n+1))
    return np.isin(lbl,1+np.where(sz>=MINSZ)[0])
H=np.full((S,S),gray(FACE),np.uint8)
H[ringF]=gray(FACE+BORDER); H[leafM]=gray(FACE+PLATEAU); H[mkveins(leafM,linesM)]=gray(FACE+PLATEAU-GROOVE)
Image.fromarray(H).resize((160,160),Image.BILINEAR).save(f"{OUT}/heightmap_20mm_bead_v3{tag}.png")
Hb=np.zeros((S,S),np.uint8)
Hb[ndi.binary_dilation(linesB,disk(r))&leafB]=255; Hb[ringB]=255
Image.fromarray(Hb).resize((160,160),Image.BILINEAR).save(f"{OUT}/heightmap_back_20mm_bead_v3{tag}.png")
print(f"baked heightmap[_back]_20mm_bead_v3{tag}.png")

# --- what-prints pair (accepted green/gray palette), hole drawn ---
BG=(233,232,228); RING=(128,129,126); LEAF=(151,186,120); VEIN=(48,86,48)
def whatprints(lm,ln,ring,name):
    img=np.zeros((S,S,3),np.uint8); img[:]=(250,250,248)
    img[rr<=S/2]=BG
    img[ring&(rr<=S/2)]=RING; img[lm]=LEAF; img[mkveins(lm,ln)]=VEIN
    P=1040; im=Image.fromarray(img).resize((P,P),Image.LANCZOS)
    d=ImageDraw.Draw(im); sc=P/S
    hxp,hyp=(cc+hx/px)*sc,(cc-hy/px)*sc; rp=DIA/2/px*sc
    d.ellipse([hxp-rp,hyp-rp,hxp+rp,hyp+rp],fill=(252,252,252),outline=(150,150,148),width=3)
    im.resize((520,520),Image.LANCZOS).save(f"{OUT}/{name}"); print("wrote",name)
whatprints(leafM,linesM,ringF,f"coin_20mm_bead_v3{tag}_whatprints_front.png")
whatprints(leafB,linesB,ringB,f"coin_20mm_bead_v3{tag}_whatprints_back.png")
