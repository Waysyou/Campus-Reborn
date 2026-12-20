"""Campus Reborn 1.0 · 独立 Blender 练习
只需要这一个文件。在 Blender 的脚本编写工作区打开，阅读代码后运行。
在下方 PROJECT 中编辑 JSON。+Y 朝校内，+X 向右，+Z 向上。
场景只会新增，不会自动保存或渲染。切到相机视角，在第 1、147、214、360 帧按 F12。
此文件由 tools/standalone.py 生成，主项目内请优先维护 engine 目录下的模块。
来源 https://github.com/Waysyou/Campus-Reborn
Waysyou 的示例 PROJECT 数据按 CC BY 4.0 共享（https://creativecommons.org/licenses/by/4.0/）。
代码采用 MIT 许可，完整声明在文件末尾。
"""
import json

PROJECT = json.loads(r'''{
  "schema": 1,
  "title": "风过中庭",
  "sign": "L U M E N",
  "fps": 30,
  "seconds": 12,
  "seed": 127,
  "reveal": [0.6, 2.85],
  "sun": {"altitude": 26, "azimuth": 305, "size": 2.1, "energy": 5.2},
  "gate": {"clear_width": 10.6, "height": 5.6, "avenue_end": 23},
  "landmark": [0, 32],
  "buildings": [
    {"id": "主楼", "center": [0, 56], "bays": 15, "floors": 4, "depth": 10, "yaw": 0, "style": "clock"},
    {"id": "西廊", "center": [-32, 35], "bays": 7, "floors": 3, "depth": 10, "yaw": 0, "style": "gallery"},
    {"id": "东廊", "center": [32, 35], "bays": 7, "floors": 3, "depth": 10, "yaw": 0, "style": "gallery"},
    {"id": "阅览室", "center": [-32, 14], "bays": 6, "floors": 2, "depth": 9, "yaw": 0, "style": "brick"},
    {"id": "艺术楼", "center": [32, 14], "bays": 6, "floors": 2, "depth": 9, "yaw": 0, "style": "brick"}
  ],
  "trees": [
    [-7.6, 4, 0, 5, 4, 6.8], [7.6, 4, 0, 5, 4, 6.8],
    [-15, 25, 0, 6.5, 4, 6.0], [15, 25, 0, 6.5, 4, 6.0],
    [-44, 4, 5.5, 0, 6, 5.0], [16, 4, 5.5, 0, 6, 5.0],
    [-49, 8, 0, 6.5, 6, 6.5], [-59, 48, 0, 5, 4, 5.8],
    [48, 8, 0, 6.5, 9, 6.5],
    [-50, 67, 6, 0, 18, 7.3], [-38, 44, 6.5, 0, 4, 6.0],
    [20, 47, 6.5, 0, 4, 6.0]
  ],
  "court": [-42, 54],
  "track": [66, 36],
  "walks": [
    [-46, 7, -5, 7, 2.8], [5, 7, 46, 7, 2.8],
    [-46, 7, -46, 46.5, 2.4], [46, 7, 46, 48, 2.4],
    [-47, 23, 52, 23, 4.0], [19, 43, 52, 43, 2.6],
    [-18, 8, -18, 23, 2.4], [18, 8, 18, 23, 2.4],
    [-27.5, 48, -14, 48, 3.6], [-46, 41, -18, 41, 2.2],
    [46, 48, 27, 48, 3.1]
  ],
  "flight": [
    [0, [-25, -69, 61], [3, 26, 2], 0, 23],
    [1.75, [-15, -50, 40], [0, 21, 2], 1.5, 23],
    [3.2, [-5, -25, 13], [0, 8, 2.5], -2.0, 22],
    [4.25, [-1.4, -8, 4.15], [0, 17, 3.4], 0, 19],
    [5.3, [0, 5, 2.05], [0, 30, 3.65], 1.5, 20],
    [6.45, [0.15, 17, 2.55], [0, 32, 3.6], -0.5, 22],
    [7.45, [3.6, 23.9, 3.0], [0, 32, 3.6], -3.5, 22],
    [8.35, [9.3, 26.5, 6.3], [0, 32, 3.5], -4.1, 21],
    [9.2, [17, 21, 17.5], [0, 31.5, 4], -2.4, 20],
    [10.7, [36, -20, 60], [4, 31, 2], 1.5, 21],
    [12, [41, -56, 92], [9, 29, 0], 0, 23]
  ],
  "phone": [[0, 0.5], [1.1, 0.49], [2, 0.36], [2.5, 0.30], [2.87, 0.23],
            [3.15, 0.18], [3.38, 0.18], [4.55, 0.51], [5, 0.5], [8.4, 0.5], [12, 0.50]]
}''')


# --- plan ---
BAY = 3.5
LEVEL = 3.6


def require(ok, message):
    if not ok:
        raise ValueError(message)


def number(n, low=-2000, high=2000):
    return type(n) in (int, float) and math.isfinite(n) and low <= n <= high


def vector(seq, size):
    return isinstance(seq, list) and len(seq) == size and all(number(n) for n in seq)


def keys(obj, spec, where):
    require(isinstance(obj, dict), f"{where} 需要 JSON 对象")
    diff = set(obj) ^ set(spec.split())
    require(not diff, f"{where} 字段缺失或拼错 {sorted(diff)}")


def validate(d):
    keys(d, "schema title sign fps seconds seed reveal sun gate landmark buildings trees court track walks flight phone", "project")
    require(d["schema"] == 1, "只支持 schema 1")
    require(isinstance(d["title"], str) and 0 < len(d["title"].strip()) <= 50, "请输入项目名")
    require(isinstance(d["sign"], str) and d["sign"].isascii() and
            all(32 <= ord(v) <= 126 for v in d["sign"]) and len(d["sign"]) <= 24,
            "sign 请使用最多 24 个 ASCII 可打印字符，中文门牌需在 Blender 另配字体")
    require(type(d["seed"]) is int, "seed 需要整数")
    require(type(d["fps"]) is int and 1 <= d["fps"] <= 120, "fps 范围 1 至 120")
    dur = d["seconds"]
    require(number(dur, 1, 600) and abs(round(dur*d["fps"])-dur*d["fps"]) < 1e-6,
            "seconds 范围 1 至 600，总帧数必须为整数")
    require(vector(d["reveal"], 2) and 0 <= d["reveal"][0] < d["reveal"][1] < dur,
            "reveal 需要两个递增的片内秒数")
    sun = d["sun"]
    keys(sun, "altitude azimuth size energy", "sun")
    for name, lo, hi in [("altitude", 1, 90), ("azimuth", 0, 360), ("size", .01, 90), ("energy", .01, 40)]:
        require(number(sun[name], lo, hi), f"sun.{name} 范围 {lo} 至 {hi}")
    g = d["gate"]
    keys(g, "height clear_width avenue_end", "gate")
    require(number(g["height"], 1, 25) and number(g["clear_width"], 3, 30)
            and number(g["avenue_end"], 5, 500), "校门尺寸或大道终点不合理")
    require(vector(d["landmark"], 2), "landmark 需要 [x,y]")
    for name in ("court", "track"):
        require(d[name] is None or vector(d[name], 2), f"{name} 需要 [x,y] 或 null")
    require(isinstance(d["walks"], list), "walks 需要数组，可留空 []")
    for i, row in enumerate(d["walks"]):
        require(vector(row, 5) and .1 < row[4] <= 30 and math.dist(row[:2],row[2:4]) > .1,
                f"walks[{i}] 需要 [起点x,起点y,终点x,终点y,宽度]")
    ids = set()
    require(isinstance(d["buildings"], list) and 1 <= len(d["buildings"]) <= 60, "需要 1 至 60 栋楼")
    for i, b in enumerate(d["buildings"]):
        tag = f"buildings[{i}]"
        keys(b, "id center bays floors depth yaw style", tag)
        require(isinstance(b["id"], str) and 0 < len(b["id"].strip()) <= 30 and b["id"] not in ids,
                f"{tag} 需要唯一的建筑名称")
        ids.add(b["id"])
        require(vector(b["center"], 2) and number(b["yaw"], -360, 360)
                and number(b["depth"], 3, 100), f"{tag} 位置、角度或进深不合法")
        for field, cap in [("bays", 50), ("floors", 30)]:
            require(type(b[field]) is int and 1 <= b[field] <= cap, f"{tag}.{field} 范围 1 至 {cap}")
        require(b["style"] in ("brick", "clock", "gallery"), f"{tag} 未知风格")
        require(b["style"] != "clock" or (b["bays"] >= 5 and b["floors"] >= 2),
                f"{tag} 钟楼至少需要 5 开间、2 层")
    require(isinstance(d["trees"], list), "trees 需要数组，可留空 []")
    total = 0
    for i, row in enumerate(d["trees"]):
        require(vector(row, 6) and type(row[4]) is int and 1 <= row[4] <= 100
                and 1 <= row[5] <= 25, f"trees[{i}] 需要 [x,y,dx,dy,整数棵数,高度]")
        total += row[4]
    require(total <= 600, "教学模板最多放置 600 棵树")
    for field in ("flight", "phone"):
        pts = d[field]
        require(isinstance(pts, list) and len(pts) >= 2, f"{field} 至少两行")
        for i, row in enumerate(pts):
            where = f"{field}[{i}]"
            require(isinstance(row, list) and len(row) == (5 if field == "flight" else 2),
                    f"{where} 列数不正确")
            require(number(row[0], 0, dur) and (not i or row[0] > pts[i-1][0]),
                    f"{where} 秒数必须严格递增")
            if field == "flight":
                require(vector(row[1], 3) and vector(row[2], 3) and number(row[3], -45, 45)
                        and number(row[4], 10, 150), f"{where} 需要 [秒,位置,目标,侧倾角,焦距]")
            else:
                require(number(row[1], 0, 1), f"{where} 横向关注点范围 0 至 1")
        require(pts[0][0] == 0 and pts[-1][0] == dur, f"{field} 首尾必须为 0 和 seconds")


def interpolate(rows, t):
    """Non-uniform cubic Hermite. Endpoint velocities vanish."""
    i = next((j for j in range(len(rows)-1) if t <= rows[j+1][0]), len(rows)-2)
    a, b = rows[i:i+2]
    dt = b[0]-a[0]
    u = min(1.0, max(0.0, (t-a[0])/dt))

    def tangent(j, col):
        if j == 0 or j == len(rows)-1:
            return 0.0
        p, q = rows[j-1], rows[j+1]
        return (q[col]-p[col]) / (q[0]-p[0])

    return [(1-3*u*u+2*u**3)*a[k] + (3*u*u-2*u**3)*b[k]
            + dt*(u*(1-u)**2*tangent(i,k) + u*u*(u-1)*tangent(i+1,k))
            for k in range(1, len(a))]


def trajectory(d):
    rows = [(t, *pos, *aim, roll, lens) for t, pos, aim, roll, lens in d["flight"]]
    fps = d["fps"]
    return [interpolate(rows, i/fps) for i in range(round(fps*d["seconds"]))]


def inspect_route(d):
    """Check every output frame. Approximate volumes, not a visibility guarantee."""
    last = None
    peak = turn = 0
    closest = math.inf
    gates = []
    bx, by = d["landmark"]
    gate = d["gate"]
    seq = trajectory(d)
    for f, (x,y,z,a,b,c,roll,lens) in enumerate(seq, 1):
        tag = f"第 {f} 帧 ({(f-1)/d['fps']:.3f}s)"
        closest = min(closest,z)
        require(z >= .25, f"{tag} 相机触地")
        require(5 <= lens <= 200, f"{tag} 插值后焦距异常")
        require(math.hypot(x-a, y-b) > .01, f"{tag} 视线过于垂直或目标与相机重合")
        if abs(y) <= 1 and z <= gate["height"]+.3:
            if abs(x) <= gate["clear_width"]/2 - .18:
                gates.append(f)
            elif abs(x) < gate["clear_width"]/2 + 1.6 or (abs(x) <= 50 and z < 2.25):
                raise ValueError(f"{tag} 相机可能碰到校门或围墙")
        require(z > 6.9 or math.hypot(x-bx, y-by) > 2.25, f"{tag} 相机进入雕塑保护范围")
        for block in d["buildings"]:
            dx, dy = x-block["center"][0], y-block["center"][1]
            angle = math.radians(block["yaw"])
            u = dx*math.cos(angle)+dy*math.sin(angle)
            v = -dx*math.sin(angle)+dy*math.cos(angle)
            clock = block["style"] == "clock" and abs(u) < 4
            if (abs(u) <= block["bays"]*BAY/2+.35 and
                    -block["depth"]/2-(5.25 if clock else 2.55 if block["style"] == "gallery" else .6) <= v <= block["depth"]/2+.35
                    and z < LEVEL*block["floors"]+(5 if clock else 1)):
                raise ValueError(f"{tag} 相机进入 {block['id']} 的近似包围盒")
        eye = x,y,z
        diff = a-x,b-y,c-z
        direction = tuple(v / math.hypot(*diff) for v in diff)
        if last:
            peak = max(peak, math.dist(last[0], eye)*d["fps"])
            delta = sum(i*j for i,j in zip(direction, last[1]))
            turn = max(turn, math.degrees(math.acos(min(1, max(-1, delta))))*d["fps"])
        last = eye,direction
    return dict(frames=len(seq), fps=d["fps"], seconds=d["seconds"], min_z=round(closest,2),
                max_mps=round(peak,2), max_turn_dps=round(turn,2),
                gate_frame=gates[len(gates)//2] if gates else None,
                buildings=len(d["buildings"]), trees=sum(t[4] for t in d["trees"]))


# --- geometry ---
"""Small mesh primitives for the teaching model. Runs inside Blender only."""
import math
from functools import lru_cache

import bpy
import bmesh
from mathutils import Vector, Matrix

TAU = 2*math.pi
Z = Vector((0, 0, 1))


@lru_cache(maxsize=3)
def sphere(level):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=level, radius=1)
    bm.verts.index_update()
    points = [v.co.copy() for v in bm.verts]
    faces = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return points, faces


class Group:
    """One local mesh per editable assembly instead of thousands of objects."""
    def __init__(self, collection, label, origin=(0, 0, 0), yaw=0):
        self.coll, self.name, self.origin, self.yaw = collection, label, origin, yaw
        self.vertices, self.faces, self.surfaces, self.palette = [], [], [], {}

    def add(self, mat, vertices, faces):
        base = len(self.vertices)
        self.vertices.extend(vertices)
        index = self.palette.setdefault(mat, len(self.palette))
        for face in faces:
            self.faces.append(tuple(base+i for i in face))
            self.surfaces.append(index)

    def box(self, m, x, y, z, w, d, h, angle=0):
        points = [(i*w/2, j*d/2, k*h/2) for k in (-1, 1)
                  for i,j in ((-1,-1), (1,-1), (1,1), (-1,1))]
        if angle:
            rot = Matrix.Rotation(angle, 3, 'Z')
            points = [rot @ Vector(p) for p in points]
        self.add(m, ((u+x, v+y, q+z) for u,v,q in points), [
            (3,2,1,0), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)])

    def pipe(self, m, start, end, radius, tip=None, sides=10):
        start, end = Vector(start), Vector(end)
        if tip is None:
            tip = radius
        direction = (end-start).normalized()
        u = direction.orthogonal().normalized()
        v = direction.cross(u)
        ring = [u*math.cos(i*TAU/sides) + v*math.sin(i*TAU/sides) for i in range(sides)]
        points = [p+r*offset for p,r in ((start,radius), (end,tip)) for offset in ring]
        faces = [(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
        faces.extend([range(sides-1,-1,-1), range(sides,sides*2)])
        self.add(m, points, faces)

    def ball(self, mat, center, radii, detail=2):
        v, f = sphere(detail)
        self.add(mat, [Vector(center)+p*Vector(radii) for p in v], f)

    def loop(self, mat, path, radius=.05, sides=8):
        """Closed pipe in a vertical or horizontal plane, no overlapping caps."""
        path = [Vector(p) for p in path]
        normal = (path[1]-path[0]).cross(path[2]-path[1]).normalized()
        vs, fs, count = [], [], len(path)
        for i, p in enumerate(path):
            tangent = (path[(i+1)%count]-path[i-1]).normalized()
            cross = tangent.cross(normal)
            for j in range(sides):
                angle = j*TAU/sides
                vs.append(p+radius*(math.cos(angle)*normal + math.sin(angle)*cross))
                a, b = i*sides, ((i+1)%count)*sides
                k = (j+1)%sides
                fs.append((a+j,a+k,b+k,b+j))
        self.add(mat, vs, fs)

    def finish(self, bevel=0):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.vertices, [], self.faces)
        for material in self.palette:
            mesh.materials.append(material)
        mesh.polygons.foreach_set("material_index", self.surfaces)
        mesh.update()
        ob = bpy.data.objects.new(self.name, mesh)
        self.coll.objects.link(ob)
        ob.location = self.origin
        ob.rotation_euler.z = math.radians(self.yaw)
        if bevel:
            mod = ob.modifiers.new("倒角", 'BEVEL')
            mod.width, mod.segments = bevel, 2
            mod.limit_method = 'ANGLE'
            mod.harden_normals = True
        return ob


# --- daylight ---
"""Daylight, paint and a spatially registered clay-to-colour reveal."""
import math

import bpy
from mathutils import Vector


def linked(collection, data):
    obj = bpy.data.objects.new(data.name, data)
    collection.objects.link(obj)
    return obj


def lighting(scene, settings):
    cfg = settings["sun"]
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = .22
    scene.world = bpy.data.worlds.new("漫射天光")
    scene.world.use_nodes = True
    tree = scene.world.node_tree
    bg = next(n for n in tree.nodes if n.type == 'BACKGROUND')
    bg.inputs['Color'].default_value = (.54, .71, .99, 1)
    bg.inputs['Strength'].default_value = .60
    sun = bpy.data.lights.new("午后", 'SUN')
    sun.energy = cfg["energy"]
    sun.angle = math.radians(cfg["size"])
    sun.color = (1, .825, .62)
    alt, bearing = (math.radians(cfg[k]) for k in ("altitude", "azimuth"))
    ray = Vector((-math.sin(bearing)*math.cos(alt), -math.cos(bearing)*math.cos(alt), -math.sin(alt)))
    linked(scene.collection, sun).rotation_euler = ray.to_track_quat('-Z','Y').to_euler()


def palette(d):
    def paint(label, rgb, rough=.68, metal=0., grain=0., shade=.69):
        material = bpy.data.materials.new(label)
        material.use_nodes = True
        material.diffuse_color = (*rgb, 1)
        tree = material.node_tree
        tree.nodes.clear()

        def node(kind, x, y):
            n = tree.nodes.new("ShaderNode"+kind)
            n.location = (x, y)
            return n

        link = tree.links.new
        pos = node("NewGeometry", -1080, 650).outputs["Position"]
        distance = node("VectorMath", -850, 660)
        distance.operation = "DISTANCE"
        link(pos, distance.inputs[0])
        distance.inputs[1].default_value = (0, 0, 1.7)
        progress = node("Value", -840, 795)
        progress.label = "上色半径 · 米"
        far = max(155, *(math.hypot(*b["center"])+b["bays"]*1.8+40 for b in d["buildings"]))
        for sec,value in zip(d["reveal"], (-14, far)):
            progress.outputs[0].default_value = value
            progress.outputs[0].keyframe_insert("default_value", frame=1+sec*d["fps"])
        delta = node("Math", -620, 670)
        delta.operation = 'SUBTRACT'
        link(progress.outputs[0], delta.inputs[0])
        # Give even the distant grass full colour at the end of the reveal.
        limit = node("Math", -630, 425)
        limit.operation = 'MINIMUM'
        limit.inputs[1].default_value = far-13
        link(distance.outputs['Value'], limit.inputs[0])
        link(limit.outputs[0], delta.inputs[1])
        amount = node("MapRange",-410,670)
        link(delta.outputs[0], amount.inputs[0])
        amount.inputs[1].default_value = -12
        amount.inputs[2].default_value = 12
        amount.interpolation_type = 'SMOOTHSTEP'
        white = node("BsdfDiffuse", -145, 495)
        white.inputs[0].default_value = (shade, shade*1.01, shade*1.035, 1)
        color = node("BsdfPrincipled", -145, 240)
        color.inputs["Roughness"].default_value = rough
        color.inputs["Metallic"].default_value = metal
        color.inputs["Base Color"].default_value = (*rgb, 1)
        if grain:
            noise = node("TexNoise", -850, 138)
            noise.inputs['Scale'].default_value = grain
            noise.inputs['Detail'].default_value = 3.5
            noise.inputs['Roughness'].default_value = .68
            link(pos, noise.inputs['Vector'])
            tint = node("MixRGB", -620, 200)
            tint.inputs[1].default_value = (*(v*.65 for v in rgb),1)
            tint.inputs[2].default_value = (*(v*1.32 for v in rgb),1)
            link(noise.outputs['Fac'], tint.inputs[0])
            link(tint.outputs[0], color.inputs['Base Color'])
            bump = node("Bump", -420, -120)
            bump.inputs['Strength'].default_value = .20
            bump.inputs['Distance'].default_value = .047
            link(noise.outputs['Fac'], bump.inputs['Height'])
            link(bump.outputs[0], color.inputs['Normal'])
        switch = node("MixShader", 200, 480)
        link(amount.outputs[0], switch.inputs[0])
        link(white.outputs[0], switch.inputs[1])
        link(color.outputs[0], switch.inputs[2])
        output = node("OutputMaterial", 420, 480)
        link(switch.outputs[0], output.inputs[0])
        return material

    return dict(
        wall=paint("暖白砂浆", (.77,.685,.52), grain=2.6),
        white=paint("浅色石灰岩", (.83,.81,.73), grain=5.5),
        tile=paint("陶板", (.53,.125,.051), grain=2),
        terra=paint("烧结砖", (.31,.064,.036), grain=2.8),
        roof=paint("锌灰", (.09,.12,.14), .49, .21, shade=.50),
        glass=paint("蓝灰玻璃", (.037,.088,.127), .185, .48, shade=.48),
        light=paint("映天玻璃", (.072,.164,.22), .23, .39, shade=.54),
        steel=paint("铝框", (.10,.123,.14), .34, .6, shade=.54),
        brass=paint("黄铜", (.98,.51,.108), .28, .75),
        gold=paint("阳极氧化铝", (.93,.33,.041), .33, .5),
        asphalt=paint("沥青", (.10,.12,.135), grain=7, shade=.46),
        stone=paint("米灰铺装", (.49,.45,.385), grain=3, shade=.65),
        joint=paint("板缝", (.19,.175,.153), shade=.54),
        grass=paint("草坪", (.148,.27,.085), grain=.47, shade=.57),
        soil=paint("沙土", (.16,.095,.04), grain=1.2),
        bark=paint("树皮", (.094,.045,.021), grain=2.3),
        leaf=[paint("树叶", c, .84, shade=.64) for c in [
            (.034,.135,.046), (.077,.226,.055), (.152,.32,.069), (.26,.39,.078),
            (.61,.172,.024), (.8,.33,.04), (.95,.51,.091)]],
        water=paint("静水", (.032,.152,.172), .13,.46, shade=.54),
        track=paint("塑胶", (.43,.093,.057), grain=3),
        court=paint("球场", (.057,.26,.24), grain=2))


# --- architecture ---
"""Adaptable teaching buildings and a gateway. All geometry is original."""
import math
import bpy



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


# --- garden ---
"""Paving, water, trees, sport and a double-helix landmark for the sample."""
import math
import random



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


# --- scene ---
"""Scene construction is non-destructive. The CLI runs it in a factory session."""
import math
import random

import bpy
from mathutils import Quaternion, Vector



def aim(camera, position, target, bank=0, lens=23):
    camera.location = position
    facing = (Vector(target)-Vector(position)).to_track_quat('-Z', 'Y')
    rotation = facing @ Quaternion((0,0,1), math.radians(bank))
    if camera.rotation_quaternion.dot(rotation) < 0:
        rotation.negate()
    camera.rotation_quaternion = rotation
    camera.data.lens = lens


def camera(scene, name):
    obj = linked(scene.collection, bpy.data.cameras.new(name))
    obj.rotation_mode = 'QUATERNION'
    obj.data.clip_end = 2500
    obj.data.clip_start = .06
    obj.data.sensor_width = 36
    return obj


def build(d, layout_only=False):
    metrics = (dict(frames=round(d['fps']*d['seconds']), gate_frame=None)
               if layout_only else inspect_route(d))
    s = bpy.data.scenes.new(d["title"])
    s.unit_settings.system = 'METRIC'
    s.render.engine = 'CYCLES'
    s.cycles.samples = 24
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 4
    s.cycles.diffuse_bounces = 2
    s.cycles.glossy_bounces = 2
    s.render.resolution_x, s.render.resolution_y = 1280, 720
    s.render.resolution_percentage = 100
    s.render.fps, s.render.fps_base = d["fps"], 1.0
    s.frame_start, s.frame_end = 1, metrics["frames"]
    s.render.filepath = "//frames/frame_"
    s.render.image_settings.file_format = 'PNG'
    s.render.use_motion_blur = True
    s.render.motion_blur_shutter = .34
    lighting(s, d)
    m = palette(d)

    def collection(label):
        col = bpy.data.collections.new(label)
        s.collection.children.link(col)
        return col

    landscaping(collection("01 道路广场"),m,d)
    entrance(collection("02 校门"),m,d)
    rng = random.Random(d["seed"])
    for i,b in enumerate(d["buildings"]):
        building(collection(f"03.{i+1} "+b["id"]),m,b,rng)
    landmark(collection("04 地标"),m,d)
    trees(collection("05 植被"),m,d)
    sport(collection("06 运动区"),m,d)
    s.camera = cam = camera(s,"飞行相机")
    for f, row in enumerate(() if layout_only else trajectory(d), 1):
        aim(cam, row[:3], row[3:6], *row[6:])
        cam.keyframe_insert(data_path="location", frame=f)
        cam.keyframe_insert(data_path="rotation_quaternion", frame=f)
        cam.data.keyframe_insert(data_path="lens", frame=f)
    for sec, label in [(0, "白模"), (d["reveal"][0], "展开"), (d["reveal"][1], "全彩")]:
        s.timeline_markers.new(label, frame=1+round(sec*d["fps"]))
    if metrics["gate_frame"]:
        s.timeline_markers.new("入校", frame=metrics["gate_frame"])
    s.timeline_markers.new("回望", frame=s.frame_end)
    s.frame_set(1)
    if bpy.context.window:
        bpy.context.window.scene = s
        if bpy.context.screen:
            for area in bpy.context.screen.areas:
                if area.type == 'VIEW_3D':
                    view = area.spaces.active
                    view.clip_end = 2500
                    view.region_3d.view_perspective = 'CAMERA'
                    view.shading.color_type = 'MATERIAL'
                    view.overlay.show_overlays = False
    return s


if __name__ == "__main__":
    validate(PROJECT)
    school = build(PROJECT)
    print("CAMPUS_OK", school.name, len(school.objects), school.frame_end)



# MIT License
#
# Copyright (c) 2026 Waysyou
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
