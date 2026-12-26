"""Generate the original SVG artwork and profile index. Python 3, standard library only."""
from pathlib import Path
from html import escape
from math import sin, cos, pi, exp
import random
import re

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
ASSETS.mkdir(exist_ok=True)


def save(name, body):
    (ASSETS / name).write_text(body, encoding='utf-8')


def path(d, stroke, width=1, opacity=1, fill='none', extra=''):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" opacity="{opacity}" {extra}/>'


def poly(points, fill, stroke='none', width=1, opacity=1):
    coords = ' '.join(f'{x:.1f},{y:.1f}' for x, y in points)
    return f'<polygon points="{coords}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" opacity="{opacity}" stroke-linejoin="round"/>'


def dot(x, y, r, color, extra=''):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}" {extra}/>'


def text(x, y, value, size, color, family='Arial, sans-serif', extra=''):
    return f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" fill="{color}" {extra}>{escape(str(value))}</text>'


def pulse(x, y, color, delay=0):
    return (dot(x, y, 3, color, 'filter="url(#glow)"') +
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="none" stroke="{color}" class="motion">'
            f'<animate attributeName="r" values="3;15" dur="3s" begin="{delay}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values=".8;0" dur="3s" begin="{delay}s" repeatCount="indefinite"/></circle>')


def definitions(accent, secondary):
    return f'''<defs>
      <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#080d19"/><stop offset=".55" stop-color="#101c30"/><stop offset="1" stop-color="#102b38"/></linearGradient>
      <radialGradient id="aura"><stop stop-color="{accent}" stop-opacity=".30"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>
      <radialGradient id="violetAura"><stop stop-color="#9a78e5" stop-opacity=".23"/><stop offset="1" stop-color="#9a78e5" stop-opacity="0"/></radialGradient>
      <linearGradient id="metal" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#f5dfb0"/><stop offset=".36" stop-color="#a8824d"/><stop offset=".7" stop-color="#e8cb91"/><stop offset="1" stop-color="#715330"/></linearGradient>
      <linearGradient id="wire" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#e1fff9"/><stop offset=".4" stop-color="{accent}"/><stop offset="1" stop-color="{secondary}"/></linearGradient>
      <linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#416b88"/><stop offset=".34" stop-color="#244b64"/><stop offset=".65" stop-color="#142c43"/><stop offset="1" stop-color="#0b1729"/></linearGradient>
      <linearGradient id="top" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#6b93a6"/><stop offset=".25" stop-color="#395f78"/><stop offset=".6" stop-color="#27475e"/><stop offset="1" stop-color="#152c42"/></linearGradient>
      <linearGradient id="side" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#31566c"/><stop offset=".45" stop-color="#142b40"/><stop offset="1" stop-color="#081422"/></linearGradient>
      <linearGradient id="foil" gradientUnits="userSpaceOnUse" x1="320" y1="0" x2="800" y2="0"><stop stop-color="#72dce9"/><stop offset=".28" stop-color="#bca6f1"/><stop offset=".45" stop-color="#fff1c3"/><stop offset=".62" stop-color="#a9c9f5"/><stop offset="1" stop-color="#72dce9"/>
        <animate attributeName="x1" values="320;320;720;720;320" keyTimes="0;.25;.55;.8;1" dur="8s" repeatCount="indefinite"/>
        <animate attributeName="x2" values="800;800;1200;1200;800" keyTimes="0;.25;.55;.8;1" dur="8s" repeatCount="indefinite"/>
      </linearGradient>
      <linearGradient id="shine" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#f6ffff" stop-opacity="0"/><stop offset=".5" stop-color="#c8ffff" stop-opacity=".24"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
      <filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="3" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
      <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="{accent}" stroke-opacity=".10" stroke-width="1"/></pattern>
      <style>
        @keyframes settle {{from{{opacity:.72;transform:translateY(7px)}}to{{opacity:1;transform:translateY(0)}}}}
        @media (prefers-reduced-motion: no-preference){{.scene{{animation:settle 1.1s ease-out both}}}}
        @media (prefers-reduced-motion: reduce){{.motion{{display:none}} .foilText{{fill:url(#metal)}}}}
      </style>
    </defs>'''


def avatar_palette(markup):
    """Blend the original cool illustration colors with the avatar's warm accents."""
    stops=[(0,(9,10,13)),(20,(18,18,20)),(40,(31,23,18)),(65,(52,31,20)),
           (95,(81,54,35)),(125,(128,88,59)),(155,(173,115,85)),
           (185,(208,167,127)),(215,(224,208,176)),(245,(240,224,192)),(255,(255,243,217))]
    def convert(match):
        value=match.group()[1:]
        r,g,b=(int(value[i:i+2],16) for i in (0,2,4))
        if r >= g >= b and r-b > 15: return match.group()
        light=.2126*r+.7152*g+.0722*b
        for (lo,a),(hi,c) in zip(stops,stops[1:]):
            if light <= hi:
                t=max(0,(light-lo)/(hi-lo))
                warm=[x+(y-x)*t for x,y in zip(a,c)]
                return '#'+''.join(f'{round(.72*original+.28*gold):02x}' for original,gold in zip((r,g,b),warm))
        return '#fff3d9'
    return re.sub(r'#[0-9a-fA-F]{6}\b',convert,markup)


def svg(width, height, label, accent, secondary, content):
    markup=(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">'
            + definitions(accent, secondary) + content + '</svg>')
    return avatar_palette(markup)


def moving_dot(d, color, duration, begin='0s', radius=3):
    return (f'<circle r="{radius}" fill="{color}" filter="url(#glow)" class="motion">'
            f'<animateMotion path="{d}" dur="{duration}s" begin="{begin}" repeatCount="indefinite"/></circle>')


def projected_sphere(cx, cy, radius):
    def project(lat, lon):
        x = cos(lat) * cos(lon)
        y = sin(lat)
        z = cos(lat) * sin(lon)
        a, b = .34, -.30
        y, z = y*cos(a)-z*sin(a), y*sin(a)+z*cos(a)
        x, y = x*cos(b)-y*sin(b), x*sin(b)+y*cos(b)
        return cx + radius*x, cy - radius*y, z

    def trace(points, color, alpha):
        d = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x,y,_ in points)
        return path(d, color, .85, alpha)

    back, front = [], []
    for lat_i in range(-10, 11):
        lat = lat_i * pi / 24
        points = [project(lat, i*2*pi/72) for i in range(73)]
        for i in range(0, 72, 3):
            segment = points[i:i+4]
            (front if sum(p[2] for p in segment) > 0 else back).append(trace(segment, 'url(#wire)', .72 if sum(p[2] for p in segment)>0 else .18))
    for lon_i in range(24):
        points = [project(-pi/2+i*pi/48, lon_i*2*pi/24) for i in range(49)]
        for i in range(0, 48, 3):
            segment = points[i:i+4]
            (front if sum(p[2] for p in segment) > 0 else back).append(trace(segment, 'url(#wire)', .64 if sum(p[2] for p in segment)>0 else .15))
    nodes, points = [], []
    rng = random.Random(15)
    for i in range(23):
        x,y,z = project(rng.uniform(-1.25,1.25), rng.uniform(0,2*pi))
        if z > .2:
            points.append((x,y))
            nodes.append(dot(x,y,2.1,'#c5fff3','filter="url(#glow)"'))
    edges=[]
    for i,(x,y) in enumerate(points):
        for u,v in points[i+1:]:
            if 18 < ((x-u)**2+(y-v)**2)**.5 < 62:
                edges.append(path(f'M{x:.1f} {y:.1f}L{u:.1f} {v:.1f}','#dfc58b',.9,.6))
    return ''.join(back + front + edges + nodes)


def hero():
    accent, secondary = '#64d8ef', '#a99dff'
    s=['<rect width="1120" height="300" rx="18" fill="url(#bg)"/>',
       '<rect width="1120" height="300" rx="18" fill="url(#grid)" opacity=".35"/>',
       '<ellipse cx="560" cy="126" rx="365" ry="150" fill="url(#aura)" opacity=".55"/>']
    rng=random.Random(24)
    for i in range(92):
        x,y=rng.uniform(12,1108),rng.uniform(9,285)
        s.append(dot(x,y,rng.choice([.5,.8,1.2]),rng.choice(['#d0b090','#f0e0c0','#ad7355']),f'opacity="{rng.uniform(.18,.55):.2f}"'))
        if i%19==0:
            s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.7" fill="#f0e0c0" class="motion"><animate attributeName="opacity" values=".15;1;.15" dur="{3+i%5}s" repeatCount="indefinite"/></circle>')
    for cx in (135,985):
        s.append(f'<circle cx="{cx}" cy="119" r="57" fill="url(#glass)" stroke="url(#metal)" stroke-width="1.5"/>')
        for r in (51,44,35):
            s.append(f'<circle cx="{cx}" cy="119" r="{r}" fill="none" stroke="#c4a578" stroke-opacity=".5" stroke-dasharray="2 5"/>')
        orbit=f'M{cx-57} 119a57 57 0 1 0 114 0a57 57 0 1 0 -114 0'
        s.append(moving_dot(orbit,'#f0e0c0',12 if cx==135 else 15,radius=2.7))
    s.append(text(135,131,'AT',34,'url(#metal)','Georgia, Times New Roman, serif','text-anchor="middle"'))
    s.append(projected_sphere(985,119,32))
    for i in range(5):
        y=224+i*15
        d=f'M0 {y}C190 {y-43} 340 {y+35} 555 {y+3}S920 {y-33} 1120 {y+1}'
        wave=f'M0 {y}C190 {y-24} 340 {y+18} 555 {y+3}S920 {y-17} 1120 {y+1}'
        s.append(path(d,'url(#wire)',1.2,.55-i*.045))
        s.append(f'<path d="{d}" fill="none" stroke="#e0d0b0" stroke-width="1" opacity=".5" stroke-dasharray="16 220" class="motion"><animate attributeName="d" values="{d};{wave};{d}" dur="{12+i}s" repeatCount="indefinite"/><animate attributeName="stroke-dashoffset" from="236" to="0" dur="{6+i}s" repeatCount="indefinite"/></path>')
    s += [text(560,43,'ENGINEERING  /  PORTFOLIO',11,'#d0b090','Consolas, monospace','text-anchor="middle" letter-spacing="3"'),
          text(560,119,'Ammar Tahoon',65,'url(#foil)','Georgia, Times New Roman, serif','text-anchor="middle" letter-spacing="-2" class="foilText"'),
          text(560,157,'AI Engineering Student · Software Developer',21,'#f0e0c0','Arial, sans-serif','text-anchor="middle"'),
          path('M454 177H666','url(#metal)',1.2,.8),
          text(560,199,'MACHINE LEARNING  /  SOFTWARE  /  DIGITAL SYSTEMS',10,'#d0b090','Consolas, monospace','text-anchor="middle" letter-spacing="1.2"'),
          '<rect x="1" y="1" width="1118" height="298" rx="17" fill="none" stroke="#a08060" stroke-opacity=".7"/>']
    return svg(1120,300,'Ammar Tahoon engineering portfolio in cyan, violet and champagne',accent,secondary,''.join(s))


class Iso:
    def __init__(self, accent):
        self.accent = accent
        self.items = []

    def p(self, x, y, z=0):
        return (320 + (x-y)*.94, 182 + (x+y)*.39 - z*.93)

    def face(self, coords, fill, stroke='none', width=1, opacity=1):
        self.items.append(poly([self.p(*p) for p in coords],fill,stroke,width,opacity))

    def line(self, a, b, color=None, width=1, opacity=1):
        x,y = self.p(*a)
        u,v = self.p(*b)
        self.items.append(path(f'M{x:.1f} {y:.1f}L{u:.1f} {v:.1f}',color or self.accent,width,opacity))

    def box(self, x, y, z, w, d, h, windows=False):
        a = self.accent
        self.face([(x+w,y,z),(x+w,y+d,z),(x+w,y+d,z+h),(x+w,y,z+h)],'url(#side)',a,.9)
        self.face([(x,y+d,z),(x+w,y+d,z),(x+w,y+d,z+h),(x,y+d,z+h)],'url(#glass)',a,.9)
        self.face([(x,y,z+h),(x+w,y,z+h),(x+w,y+d,z+h),(x,y+d,z+h)],'url(#top)',a,1.2)
        self.line((x,y+d,z+h),(x+w,y+d,z+h),'#e0fff8',1.2,.8)
        if windows:
            for level in range(1, max(2,int(h/10))):
                zz = z + level*9
                if zz+4 >= z+h: continue
                for j in range(1, max(2,int(w/10))):
                    xx = x+j*10
                    if xx+5 < x+w:
                        self.face([(xx,y+d,zz),(xx+5,y+d,zz),(xx+5,y+d,zz+3),(xx,y+d,zz+3)],a,opacity=.52)
                for j in range(1, max(2,int(d/10))):
                    yy = y+j*10
                    if yy+5 < y+d:
                        self.face([(x+w,yy,zz),(x+w,yy+5,zz),(x+w,yy+5,zz+3),(x+w,yy,zz+3)],a,opacity=.32)

    def panel(self, x, y, z, w, h, fill='url(#glass)'):
        self.face([(x,y,z),(x+w,y,z),(x+w,y,z+h),(x,y,z+h)],fill,self.accent,1.6)
        self.line((x,y,z+h),(x+w,y,z+h),'#e8fff9',1.4,.8)

    def plane_line(self, x, y, z, w, color=None, opacity=.8):
        self.line((x,y,z),(x+w,y,z),color,1.8,opacity)

    def ring(self, x, y, z, radius, color=None):
        pts = [self.p(x+radius*cos(t*2*pi/48),y+radius*sin(t*2*pi/48),z) for t in range(49)]
        d = 'M'+' L'.join(f'{u:.1f} {v:.1f}' for u,v in pts)
        self.items.append(path(d,color or self.accent,1,.75))

    def route(self, coords, color='#f5d79d'):
        pts = [self.p(*p) for p in coords]
        d = 'M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)
        self.items.append(path(d,color,2,.8,extra='stroke-linejoin="round" stroke-dasharray="5 4"'))
        self.items.append(moving_dot(d,color,4,radius=3))
        for x,y in pts[::2]: self.items.append(pulse(x,y,color))

    def base(self, w=206, d=142):
        self.box(-w/2,-d/2,-17,w,d,5)
        self.box(-w/2,-d/2,-11,w,d,8)
        self.line((-w/2,d/2,-12),(w/2,d/2,-12),'#e6c68a',1.4,.9)
        self.line((w/2,-d/2,-12),(w/2,d/2,-12),self.accent,1.4,.85)
        for x in range(int(-w/2)+8,int(w/2),12):
            self.line((x,-d/2,-2),(x,d/2,-2),width=.6,opacity=.27)
        for y in range(int(-d/2)+8,int(d/2),12):
            self.line((-w/2,y,-2),(w/2,y,-2),width=.6,opacity=.27)

    def output(self):
        return ''.join(self.items)


def datacamp(s):
    s.base()
    s.box(-87,-54,0,166,103,6)
    s.panel(-84,-52,8,160,109)
    s.plane_line(-75,-51,105,141,'#9ee8e1')
    for i,w in enumerate((45,65,38,56,42,62)):
        s.plane_line(-74+(i%2)*5,-50,92-i*10,w, '#67d8d3' if i%2==0 else '#a9a2fa')
    for i,h in enumerate((16,25,35,45)):
        s.panel(3+i*15,-49,19,8,h,'url(#top)')
    for x in range(-68,67,12): s.line((x,-38,7),(x,31,7),width=.8,opacity=.55)
    for y in range(-34,35,10): s.line((-73,y,7),(65,y,7),width=.7,opacity=.35)
    s.box(77,12,1,20,20,21)
    s.ring(87,22,24,9)


def portfolio(s):
    s.base()
    for x,y,z,w,h in [(-84,-54,22,128,90),(-58,-18,14,138,91),(-28,20,5,124,88)]:
        s.panel(x,y,z,w,h)
        s.plane_line(x+5,y+1,z+h-10,w-10,'#d6c18d')
        for j in range(3):
            xx=x+8+j*7
            px,py=s.p(xx,y+1,z+h-5)
            s.items.append(dot(px,py,1.6,s.accent))
        for row in range(2):
            for col in range(3):
                xx=x+9+col*(w-18)/3
                zz=z+9+row*(h-26)/2
                s.panel(xx,y+1,zz,(w-25)/3,(h-31)/2,'url(#top)')
    s.route([(-75,57,1),(-38,57,1),(0,57,1),(38,57,1),(78,57,1)])


def quest(s):
    s.base(218,148)
    for i in range(5):
        x=-91+i*35
        y=-40+i*10
        s.box(x,y,0,30,42,8+i*13)
        s.ring(x+15,y+20,10+i*13,10,'#dcc4ff')
    coords=[(-76,-19,18),(-41,-9,31),(-6,1,44),(29,11,57),(64,21,70)]
    s.route(coords,'#e8cd93')
    s.box(60,17,70,8,8,28)
    x,y=s.p(64,21,102)
    s.items.append(pulse(x,y,'#eac98a'))


def mall(s):
    s.base()
    s.box(-83,-46,0,152,91,16,True)
    s.box(-70,-40,16,126,75,27,True)
    s.box(-55,-34,43,98,62,24,True)
    s.box(-38,-22,67,58,38,8)
    s.ring(-8,-3,77,15,'#f3d59a')
    s.box(62,-15,0,22,42,14,True)
    s.route([(-80,56,0),(-40,56,0),(0,56,0),(40,56,0),(80,56,0)])


def nexus(s):
    s.base(222,155)
    buildings=[(-87,-54,23,22,35),(-52,-53,26,24,54),(-14,-50,25,22,39),(23,-52,27,25,51),
               (-89,-12,22,22,26),(-53,-9,23,22,32),(-15,-9,25,23,21),(26,-10,25,23,37),
               (-65,33,24,22,19),(-24,34,24,22,29),(19,34,25,23,18),(62,20,23,22,27)]
    for x,y,w,d,h in sorted(buildings,key=lambda b:b[0]+b[1]): s.box(x,y,0,w,d,h,True)
    s.route([(-98,18,1),(-60,18,1),(-32,18,1),(13,18,1),(50,18,1),(94,18,1)])


def circuit(s):
    s.base(220,154)
    for i in range(8):
        x=-95+i*25
        s.line((x,-65,0),(x,-25,0),width=1.5,opacity=.8)
        s.line((x,30,0),(x,65,0),width=1.5,opacity=.8)
        s.ring(x,-65,1,3)
        s.ring(x,65,1,3)
    s.box(-36,-28,1,72,56,14)
    s.box(-24,-18,15,48,36,5)
    for x,y in [(-80,-15),(-74,24),(57,-33),(62,13)]:
        s.box(x,y,0,14,15,12)
    s.panel(-78,-57,29,110,48)
    coords=[(-72,-56,52),(-55,-56,52),(-47,-56,65),(-37,-56,38),(-25,-56,63),(-12,-56,46),(2,-56,52),(25,-56,52)]
    s.route(coords,'#73f1df')


def calculator(s):
    s.base(190,142)
    s.box(-63,-52,0,126,100,12)
    s.box(-55,-44,12,110,25,4)
    for row in range(4):
        for col in range(4):
            s.box(-54+col*27,-10+row*13,12,20,9,4)
    s.panel(-46,-38,23,86,29)
    s.plane_line(-36,-37,39,65,'#c7f9e9')
    for x,y,z in [(-77,5,28),(68,-32,34)]:
        s.ring(x,y,z,8,'#e9c98c')


def dino(s):
    s.base(222,152)
    for y in range(-55,60,14): s.line((-100,y,0),(100,y,0),width=.7,opacity=.5)
    outline=[(-75,63),(-51,49),(-33,47),(-23,60),(-6,69),(-1,96),(10,111),(44,111),
             (44,103),(55,103),(55,89),(28,89),(28,79),(43,79),(43,71),(22,71),
             (15,54),(7,44),(12,34),(19,34),(19,2),(5,2),(5,26),(-11,26),(-22,2),
             (-37,2),(-28,33),(-46,34),(-61,43)]
    back=[s.p(x,-20,z+4) for x,z in outline]
    front=[s.p(x,-5,z+4) for x,z in outline]
    s.items.append(poly(back,'url(#side)',s.accent,1))
    for i in range(len(outline)):
        j=(i+1)%len(outline)
        s.items.append(poly([back[i],back[j],front[j],front[i]],'url(#top)',s.accent,.7))
    s.items.append(poly(front,'url(#glass)',s.accent,1.8))
    x,y=s.p(32,-4,105)
    s.items.append(dot(x,y,3.2,'#f7e0ad','filter="url(#glow)"'))
    s.line((-29,-4,47),(-9,-4,62),'#d9b9ff',1.2,.8)
    s.line((12,-4,85),(39,-4,85),'#d9b9ff',1.2,.8)
    for x,y in [(58,16),(76,-8)]: s.box(x,y,0,10,10,17)
    s.route([(-93,52,1),(-45,52,1),(0,52,1),(50,52,1),(95,52,1)],'#c4adff')


def cpu(s):
    s.base(208,150)
    for i in range(9):
        x=-88+i*22
        s.line((x,-64,0),(x,-33,0),width=1.5)
        s.line((x,33,0),(x,64,0),width=1.5)
        s.ring(x,-64,1,3)
        s.ring(x,64,1,3)
    s.box(-48,-32,0,96,64,15)
    s.box(-36,-24,15,72,48,7)
    for i in range(5):
        for j in range(3):
            s.box(-29+i*12,-17+j*12,22,8,8,2)
    s.route([(-88,-64,1),(-66,-64,1),(-66,-22,1),(-48,-22,1)],'#f0d49e')


def slides(s):
    s.base()
    for x,y,z in [(-76,-48,23),(-58,-13,15),(-29,23,6)]:
        s.panel(x,y,z,123,83)
        s.plane_line(x+8,y+1,z+70,76,'#f2d6a4')
        for i in range(3): s.plane_line(x+8,y+1,z+55-i*9,38+i*9)
        for i,h in enumerate((13,22,32)):
            s.panel(x+75+i*13,y+1,z+12,8,h,'url(#top)')
    s.route([(-85,57,0),(-45,57,0),(0,57,0),(45,57,0),(85,57,0)])


def spectra(s):
    s.base(214,152)
    def height(x,y):
        return 9 + 48*exp(-((x/58)**2+(y/42)**2)) + 9*sin(x/20)*cos(y/23)
    def tint(z):
        t=max(0,min(1,(z-3)/65))
        a=(35,100,127); b=(181,143,244)
        return '#'+''.join(f'{round(u+(v-u)*t):02x}' for u,v in zip(a,b))
    for x in range(-80,80,10):
        for y in range(-52,52,8):
            corners=[(x,y,height(x,y)),(x+10,y,height(x+10,y)),
                     (x+10,y+8,height(x+10,y+8)),(x,y+8,height(x,y+8))]
            s.face(corners,tint(sum(p[2] for p in corners)/4),'#a5dfff',.55,.93)
    s.route([(x,0,height(x,0)+2) for x in range(-75,76,15)],'#f0d39d')


def semester(s):
    s.base(200,144)
    for i in range(4):
        x=-64+i*5; y=-38-i*3; z=i*13
        s.box(x,y,z,111,73,10)
        for k in (3,6): s.line((x,y+73,z+k),(x+111,y+73,z+k),'#d4c49e',.7,.65)
    s.panel(-34,-30,54,71,44)
    for i in range(4): s.plane_line(-27,-29,87-i*7,51-i*4)
    s.route([(-78,53,0),(-38,53,0),(0,53,0),(38,53,0),(78,53,0)])


def irrigation(s):
    s.base(222,154)
    for y in range(-52,55,14):
        s.line((-98,y,0),(98,y,0),width=1.5,opacity=.7)
        for x in range(-88,95,22):
            px,py=s.p(x,y,1)
            s.items.append(dot(px,py,1.5,'#b7f5d0'))
    for x,y in [(-65,-30),(-10,12),(52,-18)]:
        s.box(x,y,0,8,8,25)
        px,py=s.p(x+4,y+4,26)
        s.items.append(pulse(px,py,'#99f5d3'))
    s.route([(-95,39,1),(-48,39,1),(0,39,1),(48,39,1),(95,39,1)])


def memory(s):
    s.base(196,144)
    for i in range(4):
        z=i*15
        s.box(-53,-37,z,106,74,9)
        for x in range(-43,45,17):
            for y in range(-27,29,17):
                s.face([(x,y,z+10),(x+10,y,z+10),(x+10,y+10,z+10),(x,y+10,z+10)],'url(#top)',s.accent,.7)
    s.route([(-76,48,1),(-55,48,1),(-55,40,24),(-55,40,45),(-55,40,60)],'#edd19a')


PROJECTS = [
    ('datacamp','DataCamp Student Club','AI learning platform','React · TypeScript · Firebase · Pyodide',
     'Bilingual learning portal with an in-browser Python sandbox, AI mentor and progress tracking.',
     'datacamp-student-club',datacamp,'#4de1d0','#8c9cff','https://datacamp-student-club.vercel.app/'),
    ('portfolio','Ammar Tahoon Portfolio','Web platform','React · Tailwind CSS · Node.js',
     'Interactive portfolio with project case studies and a content dashboard.',
     'ammar-tahoun-',portfolio,'#78baff','#ac9bff','https://ammartahoun.online/'),
    ('ai-quest','AI Quest: Engineer Path','Desktop learning','React · Electron · Vite',
     'Gamified desktop roadmap with interactive topics and progress tracking.',
     'ai-quest-engineer-path',quest,'#b39bff','#6edbea',None),
    ('smartmall','SmartMall AI OS','AI systems','Python · Docker · AI',
     'AI system concepts for shopping center operations and visitor flows.',
     'smartmall-ai-os',mall,'#6de3bb','#64b7ff',None),
    ('nexus','NEXUS 3D Emergency','Simulation','C++17 · React · TypeScript',
     'Bilingual 3D emergency simulation with routing, replay and research labs.',
     'nexus-3d-emergency',nexus,'#63c7ff','#a9a2ff','https://nexus-3d-emergency.vercel.app/'),
    ('circuit','CircuitSim Pro','Physics laboratory','C# · WPF · .NET 9',
     'Interactive circuit laboratory with measurements and an oscilloscope view.',
     'circuit-sim-pro',circuit,'#4de1d0','#9baaff',None),
    ('base-calc','Base Calc 2','Web utility','Web application · Vercel',
     'Web calculator for chained arithmetic and binary, octal, decimal and hexadecimal conversions.',
     'base-calc-2',calculator,'#88b8ff','#c9a9ff','https://basecalc2.vercel.app/'),
    ('dino','Dino Game Pro','Game development','C# · WPF · .NET 9',
     'Windows endless runner with smooth gameplay and saved scores.',
     'dino-game-pro',dino,'#b69bff','#f1ad87',None),
    ('rv32i','RV32I Team Project','Digital architecture','RISC-V · VHDL · RTL',
     'RISC-V CPU team project with RTL, simulation materials and Arabic guides.',
     'rv32i-team-project',cpu,'#64d8ef','#a99dff',None),
    ('volunteer','Volunteer Presentation','Web presentation','HTML · CSS · JavaScript',
     'Interactive web presentation for volunteer club initiatives.',
     'volunteer-presentation',slides,'#eac989','#6fcdd7',None),
    ('spectra','Spectra','Mathematics laboratory','MATLAB · Octave · Web',
     'Interactive mathematics, probability and statistics laboratory with MATLAB and Octave experiments.',
     'spectra',spectra,'#b998ff','#69d4ff',None),
    ('semester-zero','Semester Zero','Study platform','Python · PostgreSQL · SQLite',
     'Bilingual study platform for organizing course materials, practice questions, schedules and progress.',
     'semester-zero',semester,'#8eb8ff','#e1c48f',None),
    ('smart-irrigation','Smart Irrigation FPGA','FPGA design','Verilog · Simulation',
     'Verilog irrigation controller with simulation testbench, reports and documentation.',
     'smart-irrigation-fpga',irrigation,'#75dfb0','#59cce9',None),
    ('rtm-ecc','Radiation-Tolerant Memory ECC','Digital memory','VHDL · ECC · Simulation',
     'VHDL memory and error correction design with simulation documentation.',
     'radiation-tolerant-memory-ecc',memory,'#f0cb8c','#aa9cff',None),
]

# Languages are based on repository source files and project documentation.
# Markup and stylesheet formats are included alongside programming languages.
LANGUAGES = {
    'datacamp': ('TypeScript','PL/pgSQL','JavaScript','Python'),
    'portfolio': ('JavaScript','HTML','CSS'),
    'ai-quest': ('JavaScript','HTML','CSS'),
    'smartmall': ('Python','TypeScript','C++'),
    'nexus': ('TypeScript','C++','JavaScript','Python'),
    'circuit': ('C#','XAML'),
    'base-calc': ('HTML','CSS','JavaScript'),
    'dino': ('C#','XAML'),
    'rv32i': ('VHDL',),
    'volunteer': ('HTML','CSS','JavaScript'),
    'spectra': ('MATLAB','Python','TypeScript','SQL'),
    'semester-zero': ('Python','JavaScript','HTML','CSS'),
    'smart-irrigation': ('Verilog',),
    'rtm-ecc': ('VHDL',),
}
INTERFACES = {
    'datacamp':'Arabic / English', 'ai-quest':'Arabic / English',
    'nexus':'Arabic / English', 'spectra':'Arabic / English',
    'semester-zero':'Arabic / English',
}

# Each entry names the showcased projects that demonstrate the skill.
SKILLS = [
    ('Web & UI', 'Interactive interfaces and web applications',
     ('datacamp','portfolio','ai-quest','smartmall','nexus','base-calc','volunteer','spectra','semester-zero')),
    ('AI & data', 'AI assistance, analytics and intelligent systems',
     ('datacamp','smartmall','semester-zero')),
    ('Desktop applications', 'Native and Electron desktop interfaces',
     ('ai-quest','circuit','dino')),
    ('Simulation & modeling', 'Interactive models and simulation work',
     ('nexus','circuit','rv32i','spectra','smart-irrigation','rtm-ecc')),
    ('Digital logic', 'RTL, FPGA and hardware design',
     ('rv32i','smart-irrigation','rtm-ecc')),
    ('Backend & databases', 'Services, persistence and application data',
     ('datacamp','portfolio','nexus','spectra','semester-zero')),
]
LANGUAGE_KIND = {
    'Python':'Programming language', 'TypeScript':'Programming language',
    'JavaScript':'Programming language', 'C++':'Programming language',
    'C#':'Programming language', 'MATLAB':'Numerical computing',
    'VHDL':'Hardware description', 'Verilog':'Hardware description',
    'SQL':'Database language', 'PL/pgSQL':'Database language',
    'HTML':'Markup', 'CSS':'Styling', 'XAML':'Interface markup',
}


def coverage_panel(label, entries, total):
    """Render project coverage, with static bars underneath the animated layer."""
    columns=2
    rows=(len(entries)+columns-1)//columns
    height=83+rows*94+30
    s=[f'<rect width="1120" height="{height}" rx="16" fill="url(#bg)"/>',
       f'<rect width="1120" height="{height}" rx="16" fill="url(#grid)" opacity=".5"/>',
       '<ellipse cx="955" cy="38" rx="220" ry="70" fill="url(#aura)"/>']
    # Fine flowing lines echo the profile banner.
    for i in range(4):
        d=f'M700 {40+i*6}C790 {4+i*6} 890 {72+i*3} 982 {30+i*4}S1080 {12+i*5} 1120 {25+i*5}'
        s.append(path(d,'url(#metal)',1,.25))
        s.append(f'<path d="{d}" fill="none" stroke="#e0d0b0" stroke-opacity=".55" stroke-dasharray="12 160" class="motion"><animate attributeName="stroke-dashoffset" from="172" to="0" dur="{7+i}s" repeatCount="indefinite"/></path>')
    s.append(text(24,34,label,24,'#f0e0c0','Georgia, Times New Roman, serif','font-weight="700"'))
    s.append(text(25,55,f'Coverage across {total} showcased projects',13,'#d0b090','Consolas, monospace'))
    for i,(name,detail,count) in enumerate(entries):
        if not 0 <= count <= total: raise ValueError('Invalid project coverage')
        x=18+(i%columns)*550; y=72+(i//columns)*94
        start=x+18; track=496; target=round(track*count/total,2); bar_y=y+63
        clip=f'bar{i}'
        s.append(f'<rect x="{x}" y="{y}" width="532" height="83" rx="10" fill="url(#glass)" stroke="#78583d" stroke-opacity=".8"/>')
        s.append(text(start,y+27,name,19,'#f0e0c0','Arial, sans-serif','font-weight="700"'))
        s.append(text(x+512,y+26,f'{count} / {total}',13,'#e0c090','Consolas, monospace','text-anchor="end"'))
        s.append(text(start,y+47,detail,13,'#d0b090'))
        s.append(f'<rect x="{start}" y="{bar_y}" width="{track}" height="9" rx="4.5" fill="#1f1712" stroke="#795536" stroke-width=".7"/>')
        s.append(f'<rect x="{start}" y="{bar_y}" width="{target}" height="9" rx="4.5" fill="url(#metal)" opacity=".78"/>')
        s.append(f'<g class="motion"><rect x="{start}" y="{bar_y}" width="{target}" height="9" rx="4.5" fill="url(#metal)"><animate attributeName="width" values="0;0;{target}" keyTimes="0;{.04+i*.025:.3f};1" dur="1.7s" fill="freeze"/></rect></g>')
        for tick in range(1,total):
            tx=start+track*tick/total
            s.append(path(f'M{tx:.1f} {bar_y+1}v7','#1f1712',1,.55))
        s.append(f'<defs><clipPath id="{clip}"><rect x="{start}" y="{bar_y}" width="{target}" height="9" rx="4.5"/></clipPath></defs>')
        if count:
            s.append(f'<g class="motion" clip-path="url(#{clip})"><rect x="{start-45}" y="{bar_y}" width="45" height="9" fill="url(#shine)"><animate attributeName="x" from="{start-45}" to="{start+target}" dur="{4+i%3}s" begin="-{i*.4:.1f}s" repeatCount="indefinite"/></rect></g>')
    s.append(text(25,height-13,'Each segment represents one project.',12,'#d0b090','Consolas, monospace'))
    return svg(1120,height,label,'#d0b090','#ad7355',''.join(s))


def skill_coverage():
    known={p[0] for p in PROJECTS}
    entries=[]
    for name,detail,slugs in SKILLS:
        if len(set(slugs)) != len(slugs) or not set(slugs) <= known:
            raise ValueError(f'Invalid project references for {name}')
        entries.append((name,detail,len(slugs)))
    return coverage_panel('Skills by project',entries,len(PROJECTS))


def language_coverage():
    names={name for languages in LANGUAGES.values() for name in languages}
    counts={name:sum(name in langs for langs in LANGUAGES.values()) for name in names}
    entries=[(name,LANGUAGE_KIND[name],counts[name]) for name in sorted(names,key=lambda n:(-counts[n],n.casefold()))]
    return coverage_panel('Languages by project',entries,len(PROJECTS))


def skill_evidence():
    projects={p[0]:p for p in PROJECTS}
    rows=[]
    for name,detail,slugs in SKILLS:
        links=[]
        for slug in slugs:
            p=projects[slug]
            links.append(f'[{p[1]}](https://github.com/a-2m-a-r7/{p[5]})')
        rows.append(f'| {name} | '+', '.join(links)+' |')
    return '| Skill | Projects |\n| :--- | :--- |\n'+'\n'.join(rows)


def card(index, project):
    slug,title,category,stack,description,repo,scene,accent,secondary,live = project
    s=['<rect width="640" height="330" rx="15" fill="url(#bg)"/>',
       '<rect width="640" height="260" rx="15" fill="url(#grid)" opacity=".6"/>',
       '<ellipse cx="320" cy="145" rx="250" ry="145" fill="url(#aura)"/>']
    rng=random.Random(index*71)
    for i in range(44):
        x,y=rng.uniform(15,625),rng.uniform(36,249)
        s.append(dot(x,y,rng.choice([.6,.8,1.2]),rng.choice([accent,secondary,'#e6cb95']),f'opacity="{rng.uniform(.15,.6):.2f}"'))
    s.append('<ellipse cx="320" cy="146" rx="212" ry="91" fill="none" stroke="'+accent+'" stroke-opacity=".14" stroke-dasharray="2 8" transform="rotate(-11 320 146)"/>')
    s.append('<path d="M102 180C162 82 415 42 535 118" fill="none" stroke="'+secondary+'" stroke-opacity=".24" stroke-width="1.2"/>')
    s.append('<path d="M102 180C162 82 415 42 535 118" fill="none" stroke="'+accent+'" stroke-width="2" stroke-dasharray="14 240" class="motion" filter="url(#glow)"><animate attributeName="stroke-dashoffset" from="254" to="0" dur="6s" repeatCount="indefinite"/></path>')
    s += [path('M17 40V17h23 M600 17h23v23','#b69a65',1.2,.8),
          text(28,32,f'{index:02d}  /  {category.upper()}',11,'#d7bb83','Consolas, monospace','letter-spacing="1.3"'),
          text(605,32,'AT',11,'#d7bb83','Consolas, monospace','text-anchor="end"'),
          '<ellipse cx="320" cy="232" rx="152" ry="18" fill="#020711" opacity=".65"/>']
    iso=Iso(accent)
    scene(iso)
    s.append('<g transform="translate(-32 -14) scale(1.10)"><g class="scene">'+iso.output()+'</g></g>')
    s += ['<g clip-path="url(#artclip)" class="motion" opacity=".32"><rect x="-150" y="36" width="100" height="210" fill="url(#shine)" transform="skewX(-18)"><animateTransform attributeName="transform" type="translate" from="-100 0" to="850 0" dur="9s" begin="-2s" repeatCount="indefinite"/></rect></g>',
          '<rect y="260" width="640" height="70" fill="#0b1524"/>',
          path('M0 260H640','url(#metal)',1.4,.9),
          text(24,291,title,25,'#f4f5f7','Arial, sans-serif','font-weight="700"'),
          text(25,315,' · '.join(LANGUAGES[slug]),13,'#a9c4d0','Consolas, monospace'),
          '<rect x="1" y="1" width="638" height="328" rx="14" fill="none" stroke="#7493a2" stroke-opacity=".65"/>']
    body=svg(640,330,title,accent,secondary,''.join(s))
    body=body.replace('<defs>','<defs><clipPath id="artclip"><rect x="0" y="35" width="640" height="220"/></clipPath>',1)
    return body


def toolkit():
    groups=[('AI & DATA','Python','PyTorch / TensorFlow','OpenCV / NumPy'),
            ('WEB','React / TypeScript','Node.js / Firebase','Tailwind CSS'),
            ('DESKTOP','C# / .NET','WPF / Electron','Vite'),
            ('DIGITAL LOGIC','VHDL / Verilog','RTL / Simulation','RISC-V'),
            ('WORKFLOW','Git / GitHub','Docker / VS Code','Jupyter')]
    s=['<rect width="1120" height="178" rx="15" fill="url(#bg)"/>',
       '<rect width="1120" height="178" rx="15" fill="url(#grid)"/>']
    for i,(title,*lines) in enumerate(groups):
        x=18+i*220
        s.append(f'<rect x="{x}" y="22" width="204" height="128" rx="9" fill="url(#glass)" stroke="#527d8c"/>')
        s.append(text(x+13,47,title,12,'#e0c48f','Consolas, monospace','letter-spacing="1.2"'))
        for j,line in enumerate(lines): s.append(text(x+13,74+j*24,line,16,'#d5e8eb'))
    d='M25 162H1095'
    s.append(path(d,'#63dcd0',1,.65))
    s.append(moving_dot(d,'#b4fff1',6,radius=3))
    return svg(1120,178,'Technology toolkit','#62d9ce','#a89cff',''.join(s))


def languages():
    names=[('Py','Python'),('TS','TypeScript'),('JS','JavaScript'),('C++','C++'),('C#','C#'),('M','MATLAB'),
           ('HDL','VHDL'),('V','Verilog'),('SQL','SQL'),('HT','HTML'),('CSS','CSS'),('X','XAML')]
    s=['<rect width="1120" height="170" rx="15" fill="url(#bg)"/>',
       '<rect width="1120" height="170" rx="15" fill="url(#grid)"/>']
    for i,(mark,name) in enumerate(names):
        x=18+(i%6)*181; y=16+(i//6)*68
        s.append(f'<rect x="{x}" y="{y}" width="174" height="58" rx="9" fill="url(#glass)" stroke="#9a7955" stroke-opacity=".7"/>')
        s.append(f'<rect x="{x+8}" y="{y+10}" width="40" height="38" rx="6" fill="#513623" stroke="#d0b090" stroke-opacity=".7"/>')
        s.append(text(x+28,y+34,mark,12,'#f0e0c0','Consolas, monospace','text-anchor="middle" font-weight="700"'))
        s.append(text(x+55,y+35,name,16,'#f0e0c0'))
    d='M24 158H1096'
    s.extend([path(d,'#d0b090',1,.7),moving_dot(d,'#f0e0c0',7,radius=2.8)])
    return svg(1120,170,'Programming languages and web formats','#d0b090','#ad7355',''.join(s))


def intro():
    """A self-contained typing animation with a reduced-motion fallback."""
    lines=("Hi, I'm Ammar Tahoon", "AI Engineering Student",
           "Software Developer", "Building web and desktop applications",
           "Exploring AI and digital systems")
    duration=len(lines)*4
    s=['<rect x="1" y="1" width="1118" height="58" rx="10" fill="url(#bg)" stroke="#527d8c" stroke-opacity=".6"/>',
       '<style>.introFallback{display:none} @media (prefers-reduced-motion: reduce){.introFallback{display:inline}}</style>']
    for i,line in enumerate(lines):
        width=len(line)*12+4
        x=560-width/2
        start=i*4
        def timeline(points):
            merged={0:points[0][1],duration:points[-1][1]}
            for time,value in points: merged[time]=value
            ordered=sorted(merged.items())
            return ';'.join(str(v) for _,v in ordered),';'.join(f'{t/duration:.5f}' for t,_ in ordered)
        if start:
            opacity,ot=timeline([(0,0),(start,0),(start+.05,1),(start+3.7,1),(start+3.8,0)])
            widths,wt=timeline([(0,0),(start,0),(start+1.6,width),(start+3.7,width),(start+3.8,0)])
        else:
            opacity,ot=timeline([(0,1),(3.7,1),(3.8,0)])
            widths,wt=timeline([(0,0),(1.6,width),(3.7,width),(3.8,0)])
        s.append(f'<defs><clipPath id="typing{i}"><rect x="{x}" y="10" width="{width}" height="40"><animate attributeName="width" values="{widths}" keyTimes="{wt}" dur="{duration}s" repeatCount="indefinite"/></rect></clipPath></defs>')
        s.append(f'<g class="motion" opacity="{1 if i==0 else 0}"><animate attributeName="opacity" values="{opacity}" keyTimes="{ot}" dur="{duration}s" repeatCount="indefinite"/>')
        s.append(f'<g clip-path="url(#typing{i})">'+text(x,37,line,20,'#9ce6ef','Consolas, monospace')+'</g></g>')
    s.append('<g class="introFallback">'+text(560,37,lines[0],20,'#9ce6ef','Consolas, monospace','text-anchor="middle"')+'</g>')
    return svg(1120,60,'Introduction: '+lines[0],'#64d8ef','#a99dff',''.join(s))


def snapshot():
    languages_used={name for langs in LANGUAGES.values() for name in langs}
    items=[('Completed projects',len(PROJECTS)),('Skill areas',len(SKILLS)),
           ('Languages & formats',len(languages_used)),('Bilingual interfaces',len(INTERFACES))]
    colors=['#64d8ef','#a99dff','#e0c48f','#72dacc']
    s=['<rect width="1120" height="112" rx="14" fill="url(#bg)"/>',
       '<rect width="1120" height="112" rx="14" fill="url(#grid)"/>']
    for i,((label,count),color) in enumerate(zip(items,colors)):
        x=16+i*274
        s.append(f'<rect x="{x}" y="14" width="264" height="84" rx="9" fill="url(#glass)" stroke="{color}" stroke-opacity=".55"/>')
        s.append(path(f'M{x+14} 28h24',color,2,.9))
        s.append(text(x+15,72,count,32,color,'Georgia, Times New Roman, serif','font-weight="700"'))
        s.append(text(x+62,68,label,16,'#f0e0c0'))
        d=f'M{x+14} 87h236'
        s.append(moving_dot(d,color,7+i,radius=2))
    return svg(1120,112,'Showcase overview','#64d8ef','#a99dff',''.join(s))


def footer():
    s=['<rect width="1120" height="100" rx="14" fill="url(#bg)"/>']
    for i in range(7):
        s.append(path(f'M0 {65+i*5}C230 {8+i*5} 350 {100+i*4} 580 {54+i*5}S910 {10+i*5} 1120 {48+i*5}',
                      'url(#wire)',1,.22))
    s.append(text(560,43,'A M M A R  /  T A H O O N',15,'#e1c28c','Consolas, monospace','text-anchor="middle"'))
    s.append(moving_dot('M0 65C230 8 350 100 580 54S910 10 1120 48','#abfff0',8,radius=3))
    return svg(1120,100,'Ammar Tahoon portfolio footer','#64dacc','#ab9fff',''.join(s))


def gallery(indices):
    rows=[]
    for offset in range(0,len(indices),2):
        cells=[]
        for index in indices[offset:offset+2]:
            slug,title,category,stack,description,repo,scene,accent,secondary,live=PROJECTS[index]
            url='https://github.com/a-2m-a-r7/'+repo
            links=f'<a href="{url}">Repository</a>'
            if live: links+=f' · <a href="{live}">Live platform</a>'
            if slug=='rv32i': links+=' · <a href="https://github.com/a-2m-a-r7/rv32i-team-project/releases/tag/v1.0.0">Source archive</a>'
            if slug in ('portfolio','rv32i','spectra','semester-zero','smart-irrigation','rtm-ecc'): links+=' · Private repository'
            language_text=' · '.join(LANGUAGES[slug])
            interface=f'<br /><strong>Interface</strong> · {INTERFACES[slug]}' if slug in INTERFACES else ''
            cells.append(f'''    <td width="50%" valign="top">
      <a href="{url}"><img width="100%" src="./assets/{slug}.svg" alt="{escape(title)}" /></a><br />
      <strong><a href="{url}">{escape(title)}</a></strong><br />
      {escape(description)}<br />
      <strong>Languages</strong> · {escape(language_text)}<br />
      <strong>Tools</strong> · {escape(stack)}{interface}<br />
      {links}
    </td>''')
        rows.append('  <tr>\n'+'\n'.join(cells)+'\n  </tr>')
    return '<table>\n'+'\n'.join(rows)+'\n</table>'


def main():
    save('hero.svg',hero())
    save('intro.svg',intro())
    save('snapshot.svg',snapshot())
    for i,project in enumerate(PROJECTS,1): save(project[0]+'.svg',card(i,project))
    save('toolkit.svg',toolkit())
    save('languages.svg',languages())
    save('skills-coverage.svg',skill_coverage())
    save('language-coverage.svg',language_coverage())
    save('footer.svg',footer())
    readme='''<div align="center">

  <img width="100%" src="./assets/hero.svg" alt="Ammar Tahoon — AI Engineering Student and Software Developer" />

  <img width="100%" src="./assets/intro.svg" alt="Hi, I'm Ammar Tahoon, AI Engineering Student and Software Developer" />

  <a href="https://ammartahoun.online/"><img src="https://img.shields.io/badge/Portfolio-Visit-67d7df?style=flat-square&logo=googlechrome&logoColor=white&labelColor=101c30" alt="Portfolio" /></a>
  <a href="https://www.linkedin.com/in/ammar-tahoun-822222382"><img src="https://img.shields.io/badge/LinkedIn-Ammar_Tahoon-0A66C2?style=flat-square&logo=linkedin&logoColor=white&labelColor=101c30" alt="LinkedIn" /></a>
  <a href="https://www.instagram.com/a_2m_a_r7"><img src="https://img.shields.io/badge/Instagram-@a__2m__a__r7-C35B9D?style=flat-square&logo=instagram&logoColor=white&labelColor=101c30" alt="Instagram" /></a>
  <a href="https://wa.me/201140628954"><img src="https://img.shields.io/badge/WhatsApp-Chat-25A864?style=flat-square&logo=whatsapp&logoColor=white&labelColor=101c30" alt="WhatsApp" /></a>
  <a href="mailto:mart33645@gmail.com"><img src="https://img.shields.io/badge/Email-Contact-B85D55?style=flat-square&logo=gmail&logoColor=white&labelColor=101c30" alt="Email" /></a>

  [Skills](#skills) · [Featured](#featured-projects) · [Engineering](#engineering-projects) · [Completed collection](#completed-projects) · [Languages](#languages) · [Toolkit](#technical-toolkit)

</div>

## About

I'm Ammar Tahoon, an AI Engineering student at Innovation University in Egypt. I build software that connects intelligent models with practical, usable interfaces. My interests include machine learning, computer vision, NLP and software engineering.

<img width="100%" src="./assets/snapshot.svg" alt="Overview of the completed project showcase" />

## Featured projects

Selected completed projects across AI, learning and web development.

'''+gallery(list(range(4)))+'''

## Engineering projects

Completed simulations, software utilities and digital systems.

'''+gallery(list(range(4,8)))+'''

## Completed projects

More completed work across digital logic, education and applied computing.

'''+gallery(list(range(8,14)))+'''

## Skills

The bars show how many of the 14 showcased projects demonstrate each skill. Projects can appear in multiple categories. Counts reflect project coverage, not proficiency ratings.

<img width="100%" src="./assets/skills-coverage.svg" alt="Skills by number of showcased projects" />

<details>
<summary>Projects behind each skill</summary>

'''+skill_evidence()+'''

</details>

## Languages

Counts show how many showcased projects list each language or format. Arabic and English interfaces appear together in 5 showcased projects.

<img width="100%" src="./assets/language-coverage.svg" alt="Languages and formats by number of showcased projects" />

## Technical toolkit

<img width="100%" src="./assets/toolkit.svg" alt="AI and data, web, desktop, digital logic and development tools" />

<div align="center">

  [GitHub activity](https://github.com/a-2m-a-r7?tab=overview) · [Repositories](https://github.com/a-2m-a-r7?tab=repositories)

  <img width="100%" src="./assets/footer.svg" alt="Ammar Tahoon" />

  [Explore the portfolio](https://ammartahoun.online/) · [Connect on LinkedIn](https://www.linkedin.com/in/ammar-tahoun-822222382)

</div>
'''
    (ROOT/'README.md').write_text(readme,encoding='utf-8')


if __name__=='__main__': main()
