"""Standalone plan view for the AI and user, no external drawing packages."""
from html import escape
import math

from engine.plan import BAY, trajectory


def draw(data):
    points = trajectory(data)
    world = [(p[0],p[1]) for p in points]
    world.extend([(-55,-17),(55,0),(0,data["gate"]["avenue_end"]),data["landmark"]])
    for tree in data["trees"]:
        x,y,dx,dy,count,height = tree
        world.extend([(x,y),(x+dx*(count-1),y+dy*(count-1))])
    for b in data["buildings"]:
        x,y = b["center"]
        r = math.hypot(BAY*b["bays"],b["depth"])/2
        world.extend([(x-r,y-r),(x+r,y+r)])
    for x,y,a,b,_ in data["walks"]:
        world.extend([(x,y),(a,b)])
    for site,r in (("court",16),("track",29)):
        if data[site]:
            x,y = data[site]
            world.extend([(x-r,y-r),(x+r,y+r)])
    xs,ys = zip(*world)
    scale = min(1040/max(1,max(xs)-min(xs)), 812/max(1,max(ys)-min(ys)))
    cx,cy = (max(xs)+min(xs))/2,(max(ys)+min(ys))/2
    def xy(x,y):
        return (round(594+(x-cx)*scale,2), round(542-(y-cy)*scale,2))
    drawing = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1060" viewBox="0 0 1200 1060">',
               '<rect width="1200" height="1060" fill="#f6f4ed"/>',
               '<g font-family="Segoe UI, PingFang SC, Microsoft YaHei, sans-serif" fill="#193832">',
               '<rect x="39" y="105" width="1122" height="878" rx="5" fill="#e4ebe0"/>']
    add = drawing.append
    def label(x,y,value,sz,fill="#173c36",align="middle",extra=""):
        add(f'<text text-anchor="{align}" x="{x}" y="{y}" font-size="{sz}" fill="{fill}" {extra}>{escape(value)}</text>')
    label(42,66,data["title"][:22],32,align="start",extra='font-weight="700"')
    label(1155,64,"CAMPUS REBORN     /     PLAN     01",18,align="end",extra='letter-spacing="2"')
    label(1123,152,"+Y",16)
    add('<path d="M1123 165v42 M1115 176l8 -11 8 11" stroke="#204d46" stroke-width="3" fill="none"/>')
    def road(a,b,width,color):
        x1,y1 = xy(*a)
        x2,y2 = xy(*b)
        add(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{color}" stroke-width="{width*scale:.3f}"/>')
    def box(center,w,d,color,angle=0,r=0):
        x,y = xy(*center)
        add(f'<rect x="{x-w*scale/2:.2f}" y="{y-d*scale/2:.2f}" width="{w*scale:.2f}" height="{d*scale:.2f}" fill="{color}" rx="{r*scale:.2f}" transform="rotate({-angle} {x} {y})"/>')
    def dot(center,r,color):
        x,y = xy(*center)
        add(f'<circle cx="{x}" cy="{y}" r="{r:.2f}" fill="{color}"/>')
    col = "#fcf9ef"
    for x,y,a,b,w in data["walks"]:
        road((x,y),(a,b),w,col)
    g = data["gate"]
    road((0,0),(0,g["avenue_end"]),g["clear_width"]*.87,col)
    x,y = data["landmark"]
    box((x,y+5),39,30,col)
    road((-54,-10),(54,-10),10,"#b5c5bf")
    for j in range(8):
        box((0,-13.5+j),5,.52,col)
    for s in (-1,1):
        road((s*g["clear_width"]/2,0),(s*49,0),1.1,"#b96846")
    if data["track"]:
        box(data["track"],28,56,"#cf8160",r=14)
        box(data["track"],20,48,"#99bd93",r=10)
        label(*xy(*data["track"]),"操场",13)
    if data["court"]:
        box(data["court"],29,16,"#91b7ae")
        label(*xy(*data["court"]),"球场",13)
    for x,y,dx,dy,count,h in data["trees"]:
        for j in range(count):
            dot((x+dx*j,y+dy*j),min(11,scale*h*.28),"#709370")
    for b in data["buildings"]:
        x,y = xy(*b["center"])
        box(b["center"],BAY*b["bays"],b["depth"],"#39635b",b["yaw"])
        label(x,y+4,b["id"][:7]+" · "+str(b["floors"])+"F",13,"#ffffff",
              extra=f'transform="rotate({-b["yaw"]} {x} {y})"')
    dot(data["landmark"],scale*2.15,"#bf8d22")
    step = max(1,len(points)//720)
    path = " ".join("%s,%s"%xy(*p[:2]) for p in points[::step]+[points[-1]])
    add(f'<polyline points="{path}" fill="none" stroke="#df4b21" stroke-width="3" stroke-linecap="round"/>')
    for t, pos, _, _, _ in data["flight"]:
        x,y = xy(*pos[:2])
        dot(pos[:2],4,"#df4b21")
        if t in (0,data["seconds"]):
            label(x+10,y+4,f"{t:g}s",15,"#9f3519","start",extra='font-weight="700"')
    x,y = xy(0,0)
    label(x+6,y+14,"校门",13,"#183f38","start")
    label(42,1027,"以校门为原点，+Y 指向校内。橙线表示镜头路径，投影交叠处需复查高度。",17,align="start")
    label(1158,1027,f"{data['seconds']:g} s    /    {data['fps']} fps",17,align="end")
    return "\n".join(drawing+["</g>","</svg>",""])
