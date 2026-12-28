# Dimensioned 2D drawing (DIN views, method 1) for a 3D-printed case. Template: edit the
# parameters and the title block (SF) at the top, run with matplotlib, output PNG.
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
W,D,H=190,110,72; WALL=3; CH=8; PLATE=3
BTN=[(x,y+0.5) for x,y in [(-4,14),(-39,22),(-73,18),(-4,-27),(-39,-22),(-73,-25)]]
STX,STY=48.5,1.5; SP=(65,97); BD=50; BODY=24
BAT=(-D/2+3.3,-D/2+9.8); BATW=90; BATH=60  # y range, width, height
TRAY=(-69.5,69.5,D/2-3-1-66,D/2-4); MAINX=(-69.5,30.5); ADDX=(34.5,69.5)
ELH=19
fig,ax=plt.subplots(figsize=(16.5,11.7)); ax.set_aspect('equal'); ax.axis('off')
K=dict(color='k',lw=1.4); HID=dict(color='0.35',lw=0.9,ls=(0,(4,2)))
def poly(pts,ox,oy,**k):
    xs=[ox+p[0] for p in pts]+[ox+pts[0][0]]; ys=[oy+p[1] for p in pts]+[oy+pts[0][1]]; ax.plot(xs,ys,**k)
def rect(x0,y0,x1,y1,ox,oy,**k): poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],ox,oy,**k)
def circ(x,y,r,ox,oy,**k):
    ax.add_patch(Circle((ox+x,oy+y),r,fill=False,ec=k.get('color','k'),lw=k.get('lw',1),ls=k.get('ls','-')))
def dim(p1,p2,off,txt,ox,oy,vert=False):
    (x1,y1),(x2,y2)=p1,p2
    if not vert:
        y=max(y1,y2)+off if off>0 else min(y1,y2)+off
        for x,yy in ((x1,y1),(x2,y2)): ax.plot([ox+x,ox+x],[oy+yy,oy+y],color='b',lw=0.5)
        ax.annotate('',(ox+x1,oy+y),(ox+x2,oy+y),arrowprops=dict(arrowstyle='<->',color='b',lw=0.7))
        ax.text(ox+(x1+x2)/2,oy+y+1.5,txt,color='b',ha='center',va='bottom',fontsize=8)
    else:
        x=max(x1,x2)+off if off>0 else min(x1,x2)+off
        for xx,y in ((x1,y1),(x2,y2)): ax.plot([ox+xx,ox+x],[oy+y,oy+y],color='b',lw=0.5)
        ax.annotate('',(ox+x,oy+y1),(ox+x,oy+y2),arrowprops=dict(arrowstyle='<->',color='b',lw=0.7))
        ax.text(ox+x+1.5,oy+(y1+y2)/2,txt,color='b',ha='left',va='center',fontsize=8,rotation=90)
def title(t,ox,oy): ax.text(ox,oy,t,ha='center',fontsize=11,weight='bold')
# ---- Vorderansicht (Mitte oben), x horizontal, z hoch
FX,FY=0,0
rect(-W/2,0,W/2,H,FX,FY,**K); ax.plot([FX-W/2,FX+W/2],[FY+H-CH]*2,**K)
for x,y in BTN: rect(x-BODY/2,H-BD,x+BODY/2,H-3,FX,FY,**HID)
rect(STX-20,H-5-43,STX+20,H-5,FX,FY,**HID)
rect(-BATW/2,PLATE,BATW/2,PLATE+BATH,FX,FY,**HID)
ax.text(FX,FY+PLATE+BATH/2,'Akku 606090\nhochkant an der Vorderwand',ha='center',va='center',fontsize=7,color='0.3')
dim((-W/2,0),(W/2,0),-10,'190',FX,FY); dim((W/2,0),(W/2,H),10,'72',FX,FY,True)
dim((W/2,H-CH),(W/2,H),22,'Fase 8',FX,FY,True)
dim((-73,H-BD),(-73,H),-30,'Taster 50',FX,FY,True)
title('Ansicht von vorn',FX,FY+H+12)
# ---- Draufsicht (unter Vorderansicht), Vorderkante oben (Projektionsmethode 1)
TX,TY=0,-30-D/2
def T(x,y): return (x,-y)
rect(-W/2,-D/2,W/2,D/2,TX,TY,**K); ax.plot([TX-W/2,TX+W/2],[TY+D/2-CH]*2,**K)
for x,y in BTN:
    circ(*T(x,y),14,TX,TY,color='k',lw=1.2); ax.text(TX+x,TY-y,'Ø28',ha='center',va='center',fontsize=6)
circ(*T(STX,STY),12,TX,TY,color='k',lw=1.2); ax.text(TX+STX,TY-STY,'Ø24',ha='center',va='center',fontsize=6)
rect(STX-SP[0]/2,-STY-SP[1]/2,STX+SP[0]/2,-STY+SP[1]/2,TX,TY,**HID)
for sx in (-19.75,19.75):
    for sy in (-42.25,42.25): circ(STX+sx,-(STY+sy),1.6,TX,TY,color='0.35',lw=0.8)
rect(MAINX[0],-TRAY[3]+0,MAINX[1],-TRAY[3]+60,TX,TY,**HID); ax.text(TX-19.5,TY-TRAY[3]+30+12,'Hauptplatine\n100 × 60',ha='center',fontsize=7,color='0.3')
rect(ADDX[0],-TRAY[3],ADDX[1],-TRAY[3]+60,TX,TY,**HID)
rect(-BATW/2,-BAT[1],BATW/2,-BAT[0],TX,TY,**HID)
for cx,cy in ((-1,-1),(1,-1),(-1,1),(1,1)):
    x0,y0=cx*(W/2-WALL),cy*(D/2-WALL); L=15
    poly([(x0,y0),(x0-cx*L,y0),(x0,y0-cy*L)],TX,-y0*2*0+TY if False else TY,**K) if False else poly([(x0,-y0),(x0-cx*L,-y0),(x0,-y0+cy*L)],TX,TY,color='k',lw=0.8)
dim((-W/2,-D/2),(W/2,-D/2),-10,'190',TX,TY)
# Lochtabelle (Lagemaße ab linker Kante x und Vorderkante y, Draufsicht)
HOLES=[(f'T{i+1}',x,y,'Ø28') for i,(x,y) in enumerate(BTN)]+[('J',STX,STY,'Ø24')]+\
 [(f'S{i+1}',STX+sx,STY+sy,'Ø3,3 Sackl.') for i,(sx,sy) in enumerate([(-19.75,-42.25),(19.75,-42.25),(-19.75,42.25),(19.75,42.25)])]
for n,x,y,_ in HOLES:
    ax.text(TX+x+(9 if n[0]!='S' else 3),TY-y+(9 if n[0]!='S' else 3),n,fontsize=6.5,color='b')
HX,HY=-W/2-40-D,-38; CW=[18,28,28,46]; RH2=7
hdr=('Loch','x','y','Durchm.')
for r,row in enumerate([hdr]+[(n,f'{x+W/2:g}',f'{y+D/2:g}',dd) for n,x,y,dd in HOLES]):
    yy=HY-r*RH2; cx=HX
    for c,v in enumerate(row):
        rect(0,0,CW[c],RH2,cx,yy-RH2,color='k',lw=0.6)
        ax.text(cx+2,yy-RH2/2,v,fontsize=7,va='center',weight='bold' if r==0 else 'normal'); cx+=CW[c]
ax.text(HX,HY+3,'Lochtabelle (mm, x ab links, y ab vorn)',fontsize=8,weight='bold'); dim((W/2,-D/2),(W/2,D/2),10,'110',TX,TY,True)
dim((STX-SP[0]/2,-STY-SP[1]/2),(STX+SP[0]/2,-STY-SP[1]/2),-4,'Platte 65',TX,TY)
dim((STX+SP[0]/2,-STY-SP[1]/2),(STX+SP[0]/2,-STY+SP[1]/2),4,'97',TX,TY,True)
ax.text(TX-75,TY+D/2+3,'vorn',fontsize=8,color='0.3'); ax.text(TX-75,TY-D/2-6,'hinten',fontsize=8,color='0.3')
title('Draufsicht',TX,TY-D/2-28)
# ---- Seite: von links (rechts neben vorn), y horizontal, vorn links
LX,LY=W/2+40+D/2,0
def side(ox,oy,flip):
    s=-1 if flip else 1
    def P(y,z): return (s*y,z)
    pts=[P(-D/2,0),P(D/2,0),P(D/2,H),P(-D/2+CH,H),P(-D/2,H-CH)]; poly(pts,ox,oy,**K)
    rect(*P(-D/2+WALL,0),*P(D/2-WALL,PLATE),ox,oy,**HID)
    rect(*P(BAT[0],PLATE),*P(BAT[1],PLATE+BATH),ox,oy,**HID)
    rect(*P(TRAY[2],PLATE+3),*P(TRAY[3],ELH),ox,oy,**HID)
    for x,y in BTN[:3]: rect(*P(y-BODY/2,H-BD),*P(y+BODY/2,H-3),ox,oy,**HID)
    for x,y in BTN[3:]: rect(*P(y-BODY/2,H-BD),*P(y+BODY/2,H-3),ox,oy,**HID)
    dim(P(-D/2,0),P(D/2,0),-10,'110',ox,oy)
    ax.text(ox+s*(-D/2)+(-6 if not flip else 6),oy+H/2,'vorn',fontsize=8,color='0.3',ha='center',rotation=90)
side(LX,LY,False); title('Ansicht von links',LX,LY+H+12)
ax.text(LX+(TRAY[2]+TRAY[3])/2,LY+ELH/2+2,'Platinen ~19',fontsize=7,ha='center',color='0.3')
dim((TRAY[3],ELH),(TRAY[3],H-BD),D/2-TRAY[3]+8,'Luft 3',LX,LY,True)
RX,RY=-W/2-40-D/2,0
side(RX,RY,True); title('Ansicht von rechts',RX,RY+H+12)
# ---- Ansicht von unten (über der Vorderansicht, vorn unten, links bleibt links)
UX,UY=0,H+40+D/2
SI=7.5; TY_=D/2-3-1-33
rect(-W/2,-D/2,W/2,D/2,UX,UY,**K)
rect(-W/2+3.3,-D/2+3.3,W/2-3.3,D/2-3.3,UX,UY,color='k',lw=0.8)
for sx in (-1,1):
    for sy in (-1,1):
        x,y=sx*(W/2-SI),sy*(D/2-SI); circ(x,y,1.7,UX,UY,color='k',lw=0.8); circ(x,y,3.25,UX,UY,color='k',lw=0.8)
        circ(sx*(W/2-25),sy*(D/2-18),6.25,UX,UY,color='0.35',lw=0.9)
for dy in (-18,18):
    circ(50,TY_+dy,1.7,UX,UY,color='k',lw=0.8); circ(50,TY_+dy,3.25,UX,UY,color='k',lw=0.8)
rect(-BATW/2-2,BAT[0],BATW/2+2,BAT[1]+2,UX,UY,**HID)
ax.text(UX,UY+(BAT[0]+BAT[1])/2+8,'Akkuhalter (innen)',ha='center',fontsize=7,color='0.3')
ax.text(UX+50,UY+TY_+2,'Platinenrahmen',ha='center',fontsize=7,color='0.3')
ax.text(UX-W/2+25,UY+D/2-18-10,'Fuß Ø12,5',ha='center',fontsize=7,color='0.3')
ax.text(UX-W/2+SI+8,UY-D/2+SI+4,'M3 × 12 senk',fontsize=7)
dim((-W/2+SI,-D/2+SI),(W/2-SI,-D/2+SI),-(SI+8),'175',UX,UY)
dim((-W/2+SI,-D/2+SI),(-W/2+SI,D/2-SI),-(SI+8),'95',UX,UY,True)
ax.text(UX-W/2-4,UY+D/2+3,'hinten',fontsize=8,color='0.3'); ax.text(UX-W/2-4,UY-D/2-7,'vorn',fontsize=8,color='0.3')
title('Ansicht von unten (Bodenplatte 3 mm)',UX,UY+D/2+10)
# ---- Rückansicht (über Vorderansicht? Methode 1: ganz rechts)
BX,BY=W/2+40+D+40+W/2,0
rect(-W/2,0,W/2,H,BX,BY,**K)
ZU=PLATE+3+1.6+1.6
def back(x): return -x
for x,w,h,t in ((-29.5,10,4,'USB-C'),(-54.8,7,4,'Ein/Aus'),(50,22,7,'Retro-Kabel')):
    rect(back(x)-w/2,ZU,back(x)+w/2,ZU+h,BX,BY,**K); ax.text(BX+back(x),BY+ZU+h+3,t,ha='center',fontsize=7)
dim((-W/2,0),(W/2,0),-10,'190',BX,BY); dim((W/2,0),(W/2,H),10,'72',BX,BY,True)
title('Ansicht von hinten',BX,BY+H+12)
# ---- Schriftfeld rechts unten (an DIN EN ISO 7200 angelehnt)
BW=290; SX0,SY0=W/2+40+D+40+W-BW,-D-55
SF=[('Benennung','Gehäuse C «Kompakt-Pult», Variante Akku vorn'),
    ('Projekt','Arcade Bluetooth Joystick (#10364) · fambach.net'),
    ('Teile','Oberteil + Bodenplatte 3 mm'),
    ('Material','PETG oder PLA, 0,2 mm, 3 Wände, 20 %'),
    ('Datei','3d-print/gehaeuse-kompakt.scad'),
    ('Version','0.2 Entwurf'),
    ('Datum','28.12.2026'),
    ('Maßstab','ohne (nicht maßstäblich) · Einheit mm'),
    ('Projektion','Methode 1 (DIN ISO 128)'),
    ('Lizenz','CERN-OHL-S-2.0'),
    ('Zeichner','S. Fambach / Claude')]
RH=8.5
rect(0,0,BW,RH*len(SF),SX0,SY0,color='k',lw=1.4)
for i,(k,v) in enumerate(SF):
    y=SY0+RH*len(SF)-RH*(i+1)
    ax.plot([SX0,SX0+BW],[y,y],color='k',lw=0.6)
    ax.text(SX0+2,y+RH/2,k,fontsize=7,va='center',color='0.3'); ax.text(SX0+42,y+RH/2,v,fontsize=8,va='center',weight='bold' if i==0 else 'normal')
ax.plot([SX0+40,SX0+40],[SY0,SY0+RH*len(SF)],color='k',lw=0.6)
NOTE=('Platinen unter den Tastern (wie im Holzgehäuse), Akku 606090 hochkant an\n'
 'der Vorderwand, Buchsen hinten. Höhe 72 = Platinen 19 + Luft 3 + Taster 50.\n'
 'Joystick-Platte hochkant, liegt oben auf und reicht vorn über den Akku;\n'
 'Schrauben von unten (Raster 39,5 × 84,5). Gestrichelt = innen.')
NH=40; ny=SY0+RH*len(SF)
rect(0,0,BW,NH,SX0,ny,color='k',lw=1.4)
ax.text(SX0+2,ny+NH-4,'Hinweise',fontsize=7,va='top',color='0.3')
ax.text(SX0+42,ny+NH-3,NOTE,fontsize=7,va='top',linespacing=1.3)
ax.plot([SX0+40,SX0+40],[ny,ny+NH],color='k',lw=0.6)
ax.set_xlim(-W/2-60-D,W/2+40+D+40+W+20); ax.set_ylim(-D-60,H+40+D+30)
plt.savefig(__import__('sys').argv[1] if len(__import__('sys').argv)>1 else 'masszeichnung-gehaeuse-kompakt.png',dpi=110,bbox_inches='tight')
