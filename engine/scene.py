"""Scene construction is non-destructive. The CLI runs it in a factory session."""
import math
import random

import bpy
from mathutils import Quaternion, Vector

from engine import architecture, daylight, garden, plan


def aim(camera, position, target, bank=0, lens=23):
    camera.location = position
    facing = (Vector(target)-Vector(position)).to_track_quat('-Z', 'Y')
    rotation = facing @ Quaternion((0,0,1), math.radians(bank))
    if camera.rotation_quaternion.dot(rotation) < 0:
        rotation.negate()
    camera.rotation_quaternion = rotation
    camera.data.lens = lens


def camera(scene, name):
    obj = daylight.linked(scene.collection, bpy.data.cameras.new(name))
    obj.rotation_mode = 'QUATERNION'
    obj.data.clip_end = 2500
    obj.data.clip_start = .06
    obj.data.sensor_width = 36
    return obj


def build(d, layout_only=False):
    metrics = (dict(frames=round(d['fps']*d['seconds']), gate_frame=None)
               if layout_only else plan.inspect_route(d))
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
    daylight.lighting(s, d)
    m = daylight.palette(d)

    def collection(label):
        col = bpy.data.collections.new(label)
        s.collection.children.link(col)
        return col

    garden.landscaping(collection("01 道路广场"),m,d)
    architecture.entrance(collection("02 校门"),m,d)
    rng = random.Random(d["seed"])
    for i,b in enumerate(d["buildings"]):
        architecture.building(collection(f"03.{i+1} "+b["id"]),m,b,rng)
    garden.landmark(collection("04 地标"),m,d)
    garden.trees(collection("05 植被"),m,d)
    garden.sport(collection("06 运动区"),m,d)
    s.camera = cam = camera(s,"飞行相机")
    for f, row in enumerate(() if layout_only else plan.trajectory(d), 1):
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


def proof_cameras(s, d):
    """Fixed composition for layout review. Does not alter the animated camera."""
    x,y = d["landmark"]
    points = [(0,-16), (x,y)]
    for b in d["buildings"]:
        radius = math.hypot(plan.BAY*b["bays"],b["depth"])/2
        points.extend((b["center"][0]+i*radius, b["center"][1]+i*radius) for i in (-1,1))
    for key, r in [("court",16), ("track",29)]:
        if d[key]:
            points.extend((d[key][0]+i*r, d[key][1]+i*r) for i in (-1,1))
    xs,ys = zip(*points)
    cx,cy = (max(xs)+min(xs))/2, (max(ys)+min(ys))/2
    top = camera(s,"01_top")
    top.data.type = 'ORTHO'
    top.data.ortho_scale = 1.12*max(max(xs)-min(xs),(max(ys)-min(ys))*16/9)
    top.location = (cx,cy, max(250, 2*max(b["floors"]*plan.LEVEL for b in d["buildings"])))
    top.rotation_quaternion = Quaternion((1,0,0,0))
    gate = camera(s,"02_gate")
    aim(gate, (0,-22,2.3),(0,3,3.5),0,17)
    back = camera(s,"03_return")
    aim(back, (x+4, y+9, 5.3), (0,0,2.4), 0, 24)
    return [("01_top",top), ("02_gate",gate), ("03_return",back)]
