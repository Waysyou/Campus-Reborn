"""Paving, water, trees, sport and a double-helix landmark for the sample."""
import math
import random

from engine.geometry import Group, TAU


def landscaping(collection, m, d):
    end = d["gate"]["avenue_end"]
    w = d["gate"]["clear_width"]*.87
    x, y = d["landmark"]
    g = Group(collection, "道路 · 门前过街")
    g.box(m["grass"],0,0,-.23,4000,4000,.4)
    for j,(x0,y0,x1,y1,width) in enumerate(d["walks"]):
        g.box(m["stone"],(x0+x1)/2,(y0+y1)/2,-.005+j*.00002,
              math.hypot(x1-x0,y1-y0),width,.098,math.atan2(y1-y0,x1-x0))
    g.box(m["asphalt"],0,-10,.01,540,10,.085)
    g.box(m["stone"],0,-3.1,.017,110,3.78,.122)
    g.box(m["stone"],0,-17,.017,180,3.96,.122)
    g.box(m["stone"],0,(end-5)/2,.008,w,end+5,.12)
    for yy in range(-14,-5):
        g.box(m["white"],0,yy,.065,min(w,5.4),.55,.014)
    for side in (-1,1):
        for i in range(30):
            g.box(m["white"],side*(5+4.5*i), -10,.065,2.5,.13,.015)
        for yy in (-5.4,-14.6):
            g.box(m["white"],side*68, yy,.065,130,.1,.015)
        g.box(m["white"],side*(w/2+.085),end/2,.098,.19,end,.195)
        g.box(m["stone"],side*(w/2+1.5),end/2,.031,2.84,end,.104)
        for j in range(1, int(end), 2):
            g.box(m["joint"],side*(w/2+1.5),j,.092,2.7,.026,.01)
        for j in range(6, int(end), 10):
            u = side*(w/2+.45)
            g.pipe(m["steel"],(u,j,.08),(u,j,3.75),.072,.04)
            g.pipe(m["roof"],(u,j,.08),(u,j,.52),.139,.11)
            g.pipe(m["brass"],(u,j,3.75),(u,j,3.84),.18,.24)
            g.ball(m["white"],(u,j,4.04),(.218,.218,.26),3)
            g.pipe(m["roof"],(u,j,4.25),(u,j,4.38),.265,.039)
    g.finish()
    plaza = Group(collection, "院落 · 石板与分缝", (x, y, 0))
    plaza.box(m["stone"],0,5,.024,39,30,.114)
    for i in range(-6,7):
        plaza.box(m["joint"],i*3,5,.085,.018,30,.005)
    for i in range(-3,7):
        plaza.box(m["joint"],0,i*3,.085,39,.018,.005)
    for block in d["buildings"]:
        a = math.radians(block["yaw"])
        r = block["depth"]/2+2.6
        plaza.box(m["stone"],block["center"][0]-x+math.sin(a)*r,
                  block["center"][1]-y-math.cos(a)*r,.006,
                  block["bays"]*3.5+2,5.35,.116,a)
    plaza.finish()


def landmark(collection, m, d):
    g = Group(collection, "日晷 · 水盘", (*d["landmark"],0))
    for r,z,h,mat in [(3.9,.075,.23,"roof"),(3.67,.229,.29,"water"),(1.81,.28,.53,"white"),
                      (1.63,.51,.69,"brass"),(1.6,.685,1.11,"roof"),(1.7,1.1,1.21,"white")]:
        g.pipe(m[mat], (0,0,z),(0,0,h),r,sides=80)
    g.finish(.025)
    g = Group(collection, "日晷 · 交叠轨迹", (*d["landmark"],0))
    for a,r,label in [(-.59,.126,"gold"),(.47,.101,"brass")]:
        pts = []
        for i in range(112):
            u = TAU*i/112
            b = 2.24*math.sin(u)
            pts.append((b*math.cos(a), b*math.sin(a), 3.52+2.34*math.cos(u)))
        g.loop(m[label],pts,r,12)
    g.ball(m["brass"],(0,0,3.54),(.82,.82,.82),4)
    g.pipe(m["gold"],(-1.58,-.22,1.55),(1.69,.22,5.76),.115,.043,sides=16)
    ob = g.finish()
    for poly in ob.data.polygons:
        poly.use_smooth = True


def tree_shape(g, m, index):
    rng = random.Random(321+index)
    warm = index in (3,7)
    colors = m["leaf"][4:] if warm else m["leaf"][index%2:3+index%2]
    g.pipe(m["bark"],(0,0,-.02),(.01,0,.78),.037,.014,sides=9)
    for i in range(11):
        a = TAU*i/11+rng.uniform(-.14,.14)
        z = .56+.34*(i%4)/3+rng.uniform(-.05,.05)
        r = (.34 if z<.75 else .20)*rng.uniform(.8,1.21)
        dx,dy = r*math.cos(a),r*math.sin(a)
        g.pipe(m["bark"],(0,0,z-.35),(dx,dy,z),.018,.006,sides=6)
        g.ball(colors[i%2],(dx*.78,dy*.78,z),(.197,.19,.21))
        for j in range(16):
            b = j*2.4
            h = rng.uniform(-.15,.19)
            p = rng.uniform(.135,.223)*math.sqrt(1-(h/.22)**2)
            center = (dx*.8+math.cos(b)*p,dy*.8+math.sin(b)*p,z+h)
            size = rng.uniform(.05,.123)
            color_index = max(0,min(2,round(.84+3*h+rng.uniform(-.8,.83))))
            g.ball(colors[color_index],center,(size*1.16,size,size*.92),1)
    g.ball(colors[2],(0,0,.89),(.23,.26,.22))


def trees(collection, m, d):
    rng = random.Random(d["seed"])
    library = {}
    furniture = Group(collection, "树池 · 休憩长椅")
    for x,y,dx,dy,count,height in d["trees"]:
        for i in range(count):
            u,v = x+dx*i, y+dy*i
            k = rng.choice([0,1,2,4,5,6]) if rng.random()>.19 else rng.choice([3,7])
            if k not in library:
                g = Group(collection, f"乔木 {k+1}")
                tree_shape(g, m, k)
                tree = library[k] = g.finish()
            else:
                tree = library[k].copy()
                collection.objects.link(tree)
            size = height*rng.uniform(.88,1.10)
            tree.scale = (.82*size, .82*size, size*.93)
            tree.location = (u,v,.05)
            tree.rotation_euler.z = rng.random()*TAU
            if (abs(u) < 20 and 0<v<49):
                furniture.box(m["white"],u,v,.206,2.16,2.16,.39)
                furniture.box(m["soil"],u,v,.412,1.89,1.89,.031)
                side = -1 if u > 0 else 1
                if i%2==0:
                    for s in (-1,1):
                        furniture.box(m["steel"],u+side*1.28,v+s*.69,.26,.27,.085,.45)
                    for j in range(4):
                        furniture.box(m["terra"],u+side*(1.12+.122*j),v,.496,.109,1.95,.093)
                    for j in range(3):
                        furniture.box(m["terra"],u+side*1.105,v,.685+.12*j,.084,1.95,.099)
    if furniture.vertices:
        furniture.finish(.014)


def sport(collection, m, d):
    if d["track"]:
        track = Group(collection,"田径场",(*d["track"],0))
        for r, z, color in [(14, .03, "track"),(10, .045, "grass")]:
            track.box(m[color],0,0,z-.089,r*2,28,.178)
            for side in (-1,1):
                track.pipe(m[color],(0,14*side,-.102),(0,14*side,z-.002),r,sides=96)
        for lane in range(5):
            r = 10+.978*lane
            for side in (-1,1):
                track.box(m["white"],side*r,0,.055,.063,28,.016)
                for i in range(48):
                    a = (i+.5)*math.pi/48
                    track.box(m["white"],r*math.cos(a),side*(14+r*math.sin(a)),.054,
                              .063,r*math.pi/48+.012,.016,side*a)
        for side in (-1,1):
            track.box(m["white"],side*8,0,.061,.09,33,.018)
        for j in (-16.5,0,16.5):
            track.box(m["white"],0,j,.061,16,.09,.018)
        ring = [(3*math.cos(i*TAU/60),3*math.sin(i*TAU/60),.066) for i in range(60)]
        track.loop(m["white"],ring,.047)
        track.finish()
    if d["court"]:
        g = Group(collection,"球场",(*d["court"],0))
        g.box(m["track"],0,0,.011,29,16,.08)
        g.box(m["court"],0,0,.041,26,14,.035)
        for x in (-13,0,13):
            g.box(m["white"],x,0,.067,.09,14,.012)
        for side in (-1,1):
            g.box(m["white"],0,7*side,.067,26,.09,.012)
            g.box(m["white"],side*13.57,0,1.85,.12,.12,3.7)
            g.box(m["white"],side*13.18,0,3.48,.74,.15,.14)
            g.box(m["wall"],side*12.8,0,3.35,.08,1.85,1.08)
            g.loop(m["tile"],[(side*12.48+.29*math.cos(i*TAU/32),.29*math.sin(i*TAU/32),3.02)
                              for i in range(32)], .035)
        g.loop(m["white"],[(2*math.cos(i*TAU/60),2*math.sin(i*TAU/60),.073) for i in range(60)],.055)
        g.finish()
