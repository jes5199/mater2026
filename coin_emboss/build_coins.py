import numpy as np, json
from PIL import Image
from scipy import ndimage as ndi
OUT="/home/jes/mater2026/coin_emboss"
# rebuild masks from the source (masks.npz was tidied away)
src="/home/jes/.claude/channels/telegram/inbox/1784011591713-AQADdA1rG_XnsEZ-.jpg"
a=np.asarray(Image.open(src).convert("RGB")).astype(float)
lum=0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
mx=a.max(2); mn=a.min(2)
leaf=ndi.binary_fill_holes(~((lum>225)&((mx-mn)<28)))
lbl,n=ndi.label(leaf); sz=ndi.sum(np.ones_like(lbl),lbl,range(1,n+1))
leaf=np.isin(lbl,1+np.where(sz>2000)[0])
def disk(r):
    r=int(max(1,round(r))); y,x=np.ogrid[-r:r+1,-r:r+1]; return x*x+y*y<=r*r
closed=ndi.grey_closing(lum,footprint=disk(11)); bh=closed-lum
lines=((bh>22)&leaf)|(leaf&~ndi.binary_erosion(leaf,disk(5)))|((lum<45)&leaf)
lines=ndi.binary_opening(ndi.binary_closing(lines,disk(2)),disk(1))
lbl,n=ndi.label(lines); sz=ndi.sum(np.ones_like(lbl),lbl,range(1,n+1))
lines=np.isin(lbl,1+np.where(sz>40)[0])
thick=2*ndi.distance_transform_edt(lines)

# normalize into square canvas, leaf bbox -> frac of canvas (room for a border)
rows=np.where(leaf.any(1))[0]; cols=np.where(leaf.any(0))[0]
r0,r1,c0,c1=rows[0],rows[-1],cols[0],cols[-1]
crop=lambda m:m[r0:r1+1,c0:c1+1]
h,w=crop(leaf).shape
S=520; frac=0.72; sc=frac*S/max(h,w)
newh,neww=int(round(h*sc)),int(round(w*sc))
rs=lambda m:np.asarray(Image.fromarray(crop(m).astype(np.uint8)*255).resize((neww,newh),Image.NEAREST))>127
lr=rs(leaf); ll=rs(lines)
# place the motif HALFWAY between the original bbox-centred placement and the
# full centroid (mass-centre) placement — 50% interpolation of the two offsets
_cy,_cx=ndi.center_of_mass(lr)
oy0,ox0=(S-newh)//2,(S-neww)//2                 # original (bbox-centred)
oyc,oxc=S/2-_cy,S/2-_cx                          # centroid-centred
oy=int(round(oy0+0.5*(oyc-oy0))); ox=int(round(ox0+0.5*(oxc-ox0)))
def place(m):
    c=np.zeros((S,S),bool)
    ay,ax=max(0,oy),max(0,ox); my,mx=max(0,-oy),max(0,-ox)
    hh=min(newh-my,S-ay); ww=min(neww-mx,S-ax)
    c[ay:ay+hh,ax:ax+ww]=m[my:my+hh,mx:mx+ww]; return c
leafM=place(lr); linesM=place(ll)
lbl,n=ndi.label(linesM); sz=ndi.sum(np.ones_like(lbl),lbl,range(1,n+1))
linesM=np.isin(lbl,1+np.where(sz>=25)[0])
median_w=4.0

# --- height scheme: raised leaf medallion, DEBOSSED veins, raised border ---
FACE=2.40                 # coin base thickness (flat field)
PLATEAU=0.40              # leaf raised this much above the face
GROOVE=0.30               # veins cut this deep INTO the plateau (floor stays above face)
BORDER=0.45               # raised rim height above the face
TOT=FACE+max(PLATEAU,BORDER)                      # 2.85mm coin
gray=lambda mm:np.uint8(np.clip(mm/TOT*255,0,255))
MIN_W=0.5

# border ring geometry (mm, radius from centre)
RIM_MARGIN=0.6            # gap from the very edge
RIM_W=1.3                 # rim width
yy,xx=np.mgrid[0:S,0:S]; cx=(S-1)/2.0
stats={}
for D in [20,35,50]:
    px_mm=D/S; R=S/2.0
    rr=np.hypot(xx-cx,yy-cx)
    rim_out=R-RIM_MARGIN/px_mm; rim_in=rim_out-RIM_W/px_mm
    ring=(rr<=rim_out)&(rr>=rim_in)
    # size-adaptive vein widen so grooves are >=~0.5mm wide at the coin size
    target_px=MIN_W/px_mm; r=max(0,int(round((target_px-median_w)/2)))
    veins=ndi.binary_dilation(linesM,disk(r)) if r>0 else linesM.copy()
    # grooves live in the leaf INTERIOR (outline stays as the raised plateau edge)
    veins&=ndi.binary_erosion(leafM,disk(r+2))
    lbl2,n2=ndi.label(veins); sz2=ndi.sum(np.ones_like(lbl2),lbl2,range(1,n2+1))
    if n2: veins=np.isin(lbl2,1+np.where(sz2>=target_px*target_px)[0])
    # compose heightmap: face -> border ring -> leaf plateau -> deboss grooves
    H=np.full((S,S),gray(FACE),np.uint8)
    H[ring]=gray(FACE+BORDER)
    H[leafM]=gray(FACE+PLATEAU)
    H[veins]=gray(FACE+PLATEAU-GROOVE)
    Image.fromarray(H).resize((300,300),Image.BILINEAR).save(f"{OUT}/heightmap_{D}mm.png")
    # back = the mirrored leaf DRAWING (outline + veins) engraved as thin
    # grooves into a FLAT back face. Thin grooves bridge cleanly when the back
    # prints against the plate (a filled silhouette recess would be a wide
    # sagging bridge); the flat field gives a crisp first layer.
    BACK_DEPTH=0.40
    back_draw=ndi.binary_dilation(linesM,disk(r)) & leafM   # outline + veins, printable width
    Hb=np.zeros((S,S),np.uint8)
    Hb[back_draw]=255                                        # engrave leaf drawing 0.40mm deep
    Hb[ring]=255                                             # engrave the border groove too
    Hb=np.fliplr(Hb)                                         # mirror = natural flip-side
    Image.fromarray(Hb).resize((300,300),Image.BILINEAR).save(f"{OUT}/heightmap_back_{D}mm.png")
    # comparison variant: EMBOSSED (raised) back — relief only (bg=0=back face),
    # mirrored. Raised leaf + border, veins engraved into the raised plateau.
    BEMB=0.45; grayb=lambda mm:np.uint8(np.clip(mm/BEMB*255,0,255))
    He=np.zeros((S,S),np.uint8)
    He[ring]=grayb(0.45); He[leafM]=grayb(0.40); He[veins]=grayb(0.10)
    He=np.fliplr(He)
    Image.fromarray(He).resize((300,300),Image.BILINEAR).save(f"{OUT}/heightmap_backemb_{D}mm.png")
    vis=np.full((S,S,3),238,np.uint8)
    vis[ring]=(120,120,120); vis[leafM]=(150,190,120); vis[veins]=(70,110,70)
    Image.fromarray(vis).resize((440,440),Image.NEAREST).save(f"{OUT}/printview_{D}mm.png")
    # color-coded print-feasibility view (0.4mm nozzle): green = big raised
    # features (print easily), amber = fine features at the ~0.5mm nozzle limit
    # (marginal but printable), gray = flat field. everything is thickened to
    # >=0.5mm so nothing is un-printable(red) — that's the whole point.
    fmap=np.full((S,S,3),225,np.uint8)                         # flat face
    inside=(rr<=R-1)
    fmap[~inside]=(245,245,245)
    fmap[ring]=(60,150,80)                                     # border: solid
    fmap[leafM]=(120,200,120)                                  # leaf plateau: solid
    fmap[veins]=(245,175,40)                                   # veins ~0.5mm: marginal
    Image.fromarray(fmap).resize((520,520),Image.NEAREST).save(f"{OUT}/feasibility_{D}mm_raw.png")
    stats[D]=dict(px_um=round(px_mm*1000,1),groove_width_mm=round(target_px*px_mm,2),
                  groove_depth_mm=GROOVE,dilate_px=r,
                  rim_width_mm=RIM_W,rim_raise_mm=BORDER)
json.dump(dict(FACE=FACE,PLATEAU=PLATEAU,GROOVE=GROOVE,BORDER=BORDER,TOT=TOT,frac=frac,stats=stats),
          open(f"{OUT}/params.json","w"),indent=1)
print(json.dumps(stats,indent=1)); print("TOT",TOT,"face",FACE,"plateau+",PLATEAU,"groove-",GROOVE,"border+",BORDER)
