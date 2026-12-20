"""The public JSON contract. Metres, right handed, +Y toward campus, +Z up."""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "examples" / "courtyard.json"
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


def load(path=DEFAULT):
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    validate(data)
    return data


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
