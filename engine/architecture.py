"""Adaptable teaching buildings and a gateway. All geometry is original."""
import math
import bpy

from engine.geometry import Group, TAU
from engine.plan import LEVEL, BAY


def entrance(collection, m, plan):
    gate = plan["gate"]
    half, h = gate["clear_width"]/2, gate["height"]
    g = Group(collection, "门柱 · 校名墙")
    for side in (-1, 1):
        x = side*(half+.72)
        g.box(m["terra"], x, 0, h/2, 1.44, 1.7, h)
        for z, a, height, color in [(h, 1.58, .19, "white"), (.31, 1.65, .62, "roof"),
                                    (h-.32, 1.48, .07, "brass"), (.74, 1.5, .047, "brass")]:
            g.box(m[color], x, 0, z, a, a+.26, height)
        for i in range(-3, 4):
            g.box(m["tile"], x+i*.175, -.882, h/2+.16, .077, .11, max(.07,h-1.38))
        for i in range(9):
            u = side*(half+1.65+i*.53)
            g.box(m["steel"], u, .12, 1.25, .077, .28, 2.5)
        u = side*(half+10.8)
        if side == 1:
            g.box(m["wall"],u,1.41,1.85,7.9,4.2,3.7)
            g.box(m["glass"],u,-.77,2.04,7.61,.22,2.37)
            g.box(m["roof"],u,1.25,3.75,8.79,5.44,.36)
            g.box(m["tile"],u,1.25,3.52,8.37,5.12,.15)
            for dx in (-3.8,-1.90,0,1.9,3.8):
                g.box(m["white"],u+dx,-.88,2.04,.11,.14,2.44)
            for dx in (-4.45,4.45):
                g.box(m["terra"],u+dx,0,1.14,1.17,.66,2.28)
        else:
            name_x = u
            g.box(m["terra"],u,0,1.305,9.8,1,2.61)
            g.box(m["white"],u,0,2.64,10.04,1.15,.15)
            g.box(m["roof"],u,0,.24,10.06,1.13,.47)
            g.box(m["brass"],u,-.514,.6,9.74,.04,.052)
        for i in range(8):
            xx = side*(half+16.0+4*i)
            g.box(m["wall"], xx, 0, .34, 4.04, .34, .67)
            g.box(m["tile"], xx+side*1.9, 0, 1.08, .34, .48, 2.16)
            g.box(m["steel"], xx, 0, 1.95, 4, .13, .09)
            for j in range(16):
                g.box(m["steel"],xx+side*(j*.25-1.99),0,1.25,.045,.045,1.42)
        for i in range(4):
            u = side*(half+1.35+i*1.25)
            g.pipe(m["steel"], (u,-1.5,.03),(u,-1.5,.79),.094,.084)
            g.pipe(m["brass"], (u,-1.5,.68),(u,-1.5,.74),.099)
    g.finish(.015)
    if plan["sign"]:
        curve = bpy.data.curves.new("校名", "FONT")
        curve.body = plan["sign"]
        curve.align_x = curve.align_y = 'CENTER'
        curve.size = min(1.16, 11.8/max(len(curve.body),1))
        curve.extrude, curve.bevel_depth = .036,.008
        curve.materials.append(m["brass"])
        ob = bpy.data.objects.new("门牌", curve)
        ob.location = (name_x, -.53, 1.58)
        ob.rotation_euler.x = math.pi/2
        collection.objects.link(ob)


def building(collection, m, block, rng):
    levels, bays, depth = (block[k] for k in ("floors","bays","depth"))
    style = block["style"]
    origin, yaw = (*block["center"],0), block["yaw"]
    height, width, front = levels*LEVEL, bays*BAY, -depth/2
    clock, gallery = style == "clock", style == "gallery"
    shell = Group(collection, block["id"] + " · 体量", origin, yaw)
    trim = Group(collection, block["id"] + " · 窗与栏杆", origin, yaw)
    mat = m["wall" if style != "brick" else "tile"]
    shell.box(mat,0,0,height/2,width,depth,height)
    shell.box(m["roof"],0,0,.33,width+.11,depth+.11,.66)
    shell.box(m["roof"],0,0,height+.085,width+.84,depth+.88,.19)
    for dy in (-1,1):
        shell.box(m["white"],0,dy*depth/2,height+.28,width+.22,.23,.59)
    for side in (-1,1):
        shell.box(m["white"],side*width/2,0,height+.28,.23,depth,.59)
    for i in range(max(1, bays//4)):
        u = (i+.5)*width/max(1,bays//4)-width/2
        shell.box(m["wall"],u,depth*.22,height+.52,2.3,1.6,.83)
        shell.box(m["steel"],u,depth*.22,height+.98,2.43,1.71,.12)
    for j in range(levels):
        floor = j*LEVEL
        z = floor+1.88
        for sign in (-1,1):
            y = sign*depth/2
            shell.box(m["white"],0,y,floor+LEVEL-.18,width+.28,.42,.29)
            for k in range(bays):
                u = (k-(bays-1)/2)*BAY
                if clock and sign < 0 and abs(u) < 3.45:
                    continue
                pane = m["glass" if rng.random()>.28 else "light"]
                trim.box(pane,u,y+sign*.06,z,2.62,.126,2.15)
                trim.box(m["white"],u,y+sign*.14,z-1.112,2.86,.34,.12)
                trim.box(m["steel"],u,y+sign*.128,z+.54,2.61,.082,.065)
                for dx in (-.48,.48):
                    trim.box(m["steel"],u+dx,y+sign*.138,z,.075,.073,2.17)
                if sign < 0 and j == 0 and gallery and k % 2:
                    trim.box(m["terra"],u-.83,y-.16,1.31,.96,.09,2.52)
                if sign < 0 and style == "brick":
                    trim.box(m["white"],u,y-.27,z+1.11,2.91,.63,.14)
        for side in (-1,1):
            for k in (-.25,0,.25):
                trim.box(m["glass"],side*(width/2+.05),k*depth,z,.11,depth*.156,2.11)
                trim.box(m["white"],side*(width/2+.11),k*depth,z-1.1,.30,depth*.176,.13)
        if gallery:
            shell.box(m["white"],0,front-1,floor+.14,width+1,2.1,.28)
            if j:
                trim.box(m["steel"],0,front-1.86,floor+1.24,width,.08,.075)
                for k in range(bays*12):
                    trim.box(m["steel"],k*BAY/12-width/2,front-1.86,floor+.69,.047,.04,1.05)
    if gallery:
        shell.box(m["white"],0,front-1,height,width+1.2,2.88,.32)
    for k in range(bays+1):
        x = (k-bays/2)*BAY
        shell.box(m["tile" if style != "brick" else "terra"], x,
                  front-(1.87 if gallery else .23),height/2,.38,.46,height+.1)
    shell.finish(.05)
    trim.finish()
    if not clock:
        return
    g = Group(collection, block["id"]+" · 钟塔与台阶", origin, yaw)
    top = height+4.9
    g.box(m["terra"],0,front-.83,top/2,7.42,2.4,top)
    for side in (-1,1):
        g.box(m["tile"],side*3.58,front-1.98,top/2,.39,.7,top)
        g.box(m["white"],side*3.055,front-2.12,height/2,.26,.33,height+.53)
    for i in range(5):
        g.box(m["glass"],(i-2)*1.075,front-2.07,height/2+.33,1.0,.17,height-.66)
    for i in range(levels):
        g.box(m["brass"],0,front-2.22,(i+1)*LEVEL,5.5,.115,.14)
    for j in range(5):
        g.box(m["stone"],0,front-4.9+j*.6,.077+j*.078,10.8-.23*j,.72,.155+.156*j)
    for side in (-1,1):
        g.pipe(m["white"], (side*4.15,front-4,.42),(side*4.15,front-4,4.33),.22)
    g.box(m["white"],0,front-2.7,4.42,10.24,4.62,.32)
    g.box(m["roof"],0,front-2.7,4.66,10.5,4.75,.18)
    g.box(m["white"],0,front-.95,top,8.06,3.36,.31)
    g.box(m["roof"],0,front-.95,top+.25,8.35,3.51,.19)
    z = height+2.39
    g.pipe(m["brass"],(0,front-2.03,z),(0,front-2.23,z),1.91,sides=64)
    g.pipe(m["wall"],(0,front-2.22,z),(0,front-2.26,z),1.77,sides=64)
    for k in range(12):
        a = k*TAU/12
        def dial(r):
            return (math.sin(a)*r, front-2.30, z+math.cos(a)*r)
        g.pipe(m["steel"],dial(1.37),dial(1.63),.05)
    g.pipe(m["steel"],(0,front-2.36,z),(1.11,front-2.36,z+.69),.066)
    g.pipe(m["steel"],(0,front-2.36,z),(-.85,front-2.36,z+.5),.085)
    g.ball(m["brass"],(0,front-2.4,z),(.16,.12,.16))
    g.finish(.027)
