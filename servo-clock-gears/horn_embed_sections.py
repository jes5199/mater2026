import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
# h = height above the horn flange's underside (mm); CAD z = 16.2 + h
FL=19.95/2; BOSS=4.5; ROOT=11.48; TIP=13.73
C_case='#c9c9c9'; C_horn='#8aa0b8'; C_scr='#555'; C_pla='#e8b04a'; C_bad='#d9534f'
def horn(ax, flip=False, y0=0, screws='stock'):
    s=-1 if flip else 1
    def R(x,y,w,h,c,**k): ax.add_patch(Rectangle((x,y0+s*y if not flip else y0+s*(y+h)),w,h,fc=c,ec='k',lw=.6,**k))
    R(-FL,0,2*FL,2.5,C_horn); R(-BOSS,-2.0,2*BOSS,2.0,C_horn)
    for x in (-7,7):
        if screws=='pins':
            R(x-1.5,0,3,6.0,C_scr); R(x-2.85,6.0,5.7,1.65,C_scr)
    R(-2.7,2.5,5.4,1.5,C_scr)  # centre screw head
def case(ax, y0=0):
    ax.add_patch(Polygon([(-16,y0+0.8),(-FL-0.05,y0+0.8),(-FL-0.05,y0-0.3),(-BOSS-0.3,y0-0.3),(-BOSS-.3,y0-2.4),(BOSS+.3,y0-2.4),(BOSS+.3,y0-0.3),(FL+.05,y0-0.3),(FL+.05,y0+0.8),(16,y0+0.8),(16,y0-3.5),(-16,y0-3.5)],fc=C_case,ec='k',lw=.6))
def gear_outline(ax, bottom, top, y0=0, flip=False):
    s=-1 if flip else 1
    pts=[(-TIP,bottom),(-FL-0.15,bottom),(-FL-0.15,2.5),(-3,2.5),(-3,top),(-TIP,top)]
    for side in (1,-1):
        ax.add_patch(Polygon([(side*x, y0+s*y) for x,y in pts],fc=C_pla,ec='k',lw=.6,alpha=.85))
fig,axs=plt.subplots(1,3,figsize=(17,6.4))
# --- A: the space around the horn
ax=axs[0]; case(ax); horn(ax); gear_outline(ax,1.3,9.3)
for x in (-7,7):
    ax.add_patch(Rectangle((x-1.7,1.3),3.4,4.8,fc='w',ec='k',lw=.5)); ax.add_patch(Rectangle((x-3.2,6.1),6.4,3.2,fc='w',ec='k',lw=.5))
    ax.add_patch(Rectangle((x-1.5,1.3),3,4.8-0.1,fc=C_scr)); ax.add_patch(Rectangle((x-2.8,6.1),5.6,1.9,fc=C_scr))
ax.annotate('case top 0.8 above the\nhorn underside, right up\nto the horn edge',(-12,0.8),(-15.5,-6.5),arrowprops=dict(arrowstyle='->'),fontsize=8.5)
ax.annotate('spline boss Ø9 × 2\n(goes into the servo)',(0,-1),(3,-6.5),arrowprops=dict(arrowstyle='->'),fontsize=8.5)
ax.annotate('horn Ø19.95 × 2.5\n(metal, 4 × M3 tapped)',(-9,1.2),(-15.5,12.5),arrowprops=dict(arrowstyle='->'),fontsize=8.5)
ax.annotate('pinion (PLA)\nnow: 1.2 recess, 0.5 above case',(11,5),(4,12.5),arrowprops=dict(arrowstyle='->'),fontsize=8.5)
ax.set_title('A. Today\'s pinion on the horn (section through 2 screws)\nThe horn hangs 1.3 out of the gear; nothing fits under or around its rim',fontsize=10)
# --- B: why a print-pause cap can't hold torque
ax=axs[1]; y0=2.0
ax.add_patch(Rectangle((-16,-0.6),32,0.6,fc='#777')); ax.text(-15.5,-0.45,'print bed',color='w',fontsize=8)
horn(ax,y0=y0,screws='pins')
# cavity = vertical sweep of the horn: Ø20.3 cylinder up to the pause
ax.add_patch(Rectangle((-FL-0.15,y0),2*FL+0.3,7.65,fill=False,ec=C_bad,lw=1.6,ls='--'))
for side in (1,-1):
    ax.add_patch(Polygon([(side*x,y) for x,y in [(FL+0.15,y0+1.3),(TIP,y0+1.3),(TIP,y0+9.3),(FL+0.15,y0+9.3)]],fc=C_pla,ec='k',lw=.6,alpha=.85))
ax.add_patch(Rectangle((-FL-0.15,y0+7.65),2*FL+0.3,1.65,fc=C_pla,ec='k',lw=.6,alpha=.85))
ax.add_patch(Rectangle((-TIP,0),2*TIP-0.0,y0+1.3-0.2,fc='#f3dcae',ec='k',lw=.4,hatch='///',alpha=.6))
ax.plot([-16,16],[y0+7.65]*2,color=C_bad,lw=1); ax.text(14.2,y0+7.3,'pause\nlayer',color=C_bad,fontsize=8)
ax.annotate('hollow (red dashes): the round horn must\ndrop straight in, so its whole Ø20 outline\nstays empty up to the pause; nothing\ngets printed around the pins',(0,y0+6.5),(-15.8,14.0),arrowprops=dict(arrowstyle='->',color=C_bad),fontsize=8,color=C_bad)
ax.annotate('support needed: the boss holds\nthe horn 2 mm off the bed',(-11,1),(-15.8,-6),arrowprops=dict(arrowstyle='->'),fontsize=8)
ax.set_title('B. Print-pause embed, servo side down\nThe lid only sits on top of the pins: no grip on torque',fontsize=10)
# --- C: proposed pin variant
ax=axs[2]; case(ax); horn(ax,screws='pins'); 
for side in (1,-1):
    ax.add_patch(Polygon([(side*x,y) for x,y in [(FL+0.15,1.3),(TIP,1.3),(TIP,9.3),(3,9.3),(3,2.5),(FL+0.15,2.5)]],fc=C_pla,ec='k',lw=.6,alpha=.85))
for x in (-7,7):
    ax.add_patch(Polygon([(x-2.9,2.5),(x-2.9,6.0),(x-1.5-0.05,6.0),(x-1.5-.05,2.5)],fc='none'))
ax.annotate('M3 button-head pins,\nthreaded in flush with\nthe horn underside',(7,7),(4.5,12.5),arrowprops=dict(arrowstyle='->'),fontsize=8.5)
ax.annotate('blind pockets, slightly\nundersize: heat-set the\nhorn in (or epoxy)',(-7,5),(-15.5,12.5),arrowprops=dict(arrowstyle='->'),fontsize=8.5)
ax.annotate('centre hole for the\nspline screw + driver',(0,8.5),(-6,-6.5),arrowprops=dict(arrowstyle='->'),fontsize=8.5)
ax.set_title('C. What works: pin pockets, no pause\nPrint outer face down (no support); press the pinned horn in from below',fontsize=10)
for ax in axs:
    ax.set_xlim(-16.5,16.5); ax.set_ylim(-7.5,18.5); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_visible(False)
fig.suptitle('Mater pinion: the servo horn inside the gear (sections through the pinion axis, mm, h = 0 at the horn underside)',fontsize=12)
plt.tight_layout(); plt.savefig('horn_embed_sections.png',dpi=130)
