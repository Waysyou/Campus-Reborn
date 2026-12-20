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
