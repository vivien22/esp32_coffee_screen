S=22; W=19.5; L=26.5; ox=150; oy=70
def X(x): return ox+x*S
def Y(y): return oy+y*S
o=[]
a=o.append
a(f'<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="{int(oy+L*S+110)}" font-family="Arial" font-size="13">')
a('<rect width="100%" height="100%" fill="white"/>')
a(f'<text x="20" y="28" font-size="18" font-weight="bold">FPC adapter board, 8 pins: top view (back at the top, front at the bottom). Caliper measurements of 2026-12-15</text>')
a(f'<text x="20" y="48" fill="#555">Red letters = dimensions, values in the table. Dashed = not yet measured (L, M, N, post).</text>')
a(f'<rect x="{X(0)}" y="{Y(0)}" width="{W*S}" height="{L*S}" fill="#2e7d32" fill-opacity=".25" stroke="#1b5e20" stroke-width="2"/>')
# holes
hy=17.0
for hx in (3.0,W-3.0):
    a(f'<circle cx="{X(hx)}" cy="{Y(hy)}" r="{1.5*S}" fill="white" stroke="black" stroke-width="2"/>')
# header
for r in (3.5,6.0):
    for i in range(4):
        x=W/2+0.5+(i-1.5)*2.54
        a(f'<rect x="{X(x)-5}" y="{Y(r)-5}" width="10" height="10" fill="#c9a227" stroke="black"/>')
a(f'<rect x="{X(W/2+0.5-5.08)-8}" y="{Y(3.5)-11}" width="{10.16*S/2.54*2.54/1+16-0.0:.0f}" height="{2.5*S+22}" fill="none" stroke="#333" stroke-dasharray="4 3"/>')
# connector
cw,cd=9,7
a(f'<rect x="{X((W-cw)/2)}" y="{Y(L-cd)}" width="{cw*S}" height="{cd*S}" fill="#ddd" stroke="#333" stroke-dasharray="5 3" stroke-width="2"/>')
a(f'<text x="{X(W/2)}" y="{Y(L-cd/2)+4}" text-anchor="middle" fill="#333">FPC connector (opens to the front)</text>')
a(f'<text x="{X(W/2)}" y="{Y(1.2)}" text-anchor="middle" fill="#333">2 x 4 header (back)</text>')
def dim(x1,y1,x2,y2,lab,tx,ty,anchor='middle'):
    a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#c62828" stroke-width="1.5" marker-start="url(#m)" marker-end="url(#m)"/>')
    a(f'<text x="{tx}" y="{ty}" fill="#c62828" font-weight="bold" font-size="16" text-anchor="{anchor}">{lab}</text>')
a('<defs><marker id="m" markerWidth="6" markerHeight="6" refX="3" refY="3" orient="auto"><circle cx="3" cy="3" r="2" fill="#c62828"/></marker></defs>')
# A width (top)
dim(X(0),Y(0)-22,X(W),Y(0)-22,'A',X(W/2),Y(0)-28)
# B length (left)
dim(X(0)-40,Y(0),X(0)-40,Y(L),'B',X(0)-50,Y(L/2),'end')
# C hole to left edge
dim(X(0),Y(hy)-48,X(3.0),Y(hy)-48,'C',X(1.5),Y(hy)-54)
# D hole to rear edge (on right outside)
dim(X(W)+30,Y(0),X(W)+30,Y(hy),'D',X(W)+40,Y(hy/2),'start')
# F hole spacing
dim(X(3.0),Y(hy)+40,X(W-2.7),Y(hy)+40,'F',X(W/2),Y(hy)+34)
# G, H rows from rear edge (left outside)
dim(X(0)-18,Y(0),X(0)-18,Y(3.5),'G',X(0)-24,Y(1.8),'end')
dim(X(0)-18,Y(0),X(0)-18,Y(6.0),'H',X(0)-24,Y(5.2)+14,'end')
# E diameter
a(f'<text x="{X(3.0)+36}" y="{Y(hy)+4}" fill="#c62828" font-weight="bold" font-size="16">E (Ø)</text>')
# J connector width
dim(X((W-cw)/2),Y(L)+22,X((W+cw)/2),Y(L)+22,'J',X(W/2),Y(L)+40)
# K connector depth
dim(X(W)+30,Y(L-cd),X(W)+30,Y(L),'K',X(W)+40,Y(L-cd/2),'start')
# legend
lx=600; ly=90; fw='font-weight="bold"'
rows=[('A','board width','19.5'),('B','board length','26.5'),('C','hole centre to nearest long edge','3.0'),
('D','hole centre to back edge (header side)','17.0'),('E','hole diameter','3.0'),('F','distance between the two holes','13.5'),
('G','back edge to 1st row of header pins','3.5'),('H','back edge to 2nd row of header pins','6.0'),
('J','FPC connector width','9.0'),('K','FPC connector depth (from the front edge)','7.0')]
a(f'<text x="{lx}" y="{ly-14}" font-weight="bold" font-size="15">Dimensions (caliper)</text>')
for i,(k,t,v) in enumerate(rows):
    y=ly+i*30
    a(f'<text x="{lx}" y="{y}" fill="#c62828" font-weight="bold" font-size="16">{k}</text><text x="{lx+25}" y="{y}">{t}</text><text x="{lx+400}" y="{y}" font-weight="bold">{v} mm</text>')
y=ly+len(rows)*30+15
for t in ['Still to measure (side view and post):','L  board thickness (1.6 ?)','M  height of the FPC connector above the board','N  height of the male header above the board, and pin length below','P  enclosure post at (6.5, 59): diameter, usable thread depth, height','Pin 1 of the header: side still to note']:
    a(f'<text x="{lx}" y="{y}" {fw if t.startswith("Still") else ""}>{t}</text>'); y+=24
a('</svg>')
open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','images','fpc_adapter_dimensions.svg'),'w',encoding='utf-8',newline='\r\n').write('\n'.join(o))
