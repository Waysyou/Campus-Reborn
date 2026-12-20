"""Private worker invoked with factory-startup and a local JSON job."""
import json
from pathlib import Path
import sys
import time

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine import scene
from engine.storage import valid_png, write_json


def configure_device(s, requested):
    order = ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI")
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in order if requested=="auto" else (requested.upper(),):
        if backend == "CPU":
            break
        try:
            prefs.compute_device_type = backend
            prefs.refresh_devices()
        except (TypeError, ValueError, RuntimeError):
            continue
        found = [dev.name for dev in prefs.devices if dev.type == backend]
        if found:
            for dev in prefs.devices:
                dev.use = dev.type == backend
            s.cycles.device = "GPU"
            s.cycles.denoiser = "OPTIX" if backend == "OPTIX" else "OPENIMAGEDENOISE"
            return backend+" / "+", ".join(found)
    if requested not in ("auto", "cpu"):
        raise ValueError(f"未找到 {requested} 设备，请用 --device cpu 和新目录")
    s.cycles.device = "CPU"
    s.cycles.denoiser = "OPENIMAGEDENOISE"
    return "CPU"


def save_clean_scene(s, folder):
    # Only reached for a freshly generated sample in the dedicated factory process.
    target = folder/"scene.blend"
    if target.exists():
        raise ValueError("scene.blend 已存在，保留现有工程。请换新 --out")
    for other in list(bpy.data.scenes):
        if other != s:
            bpy.data.scenes.remove(other)
    bpy.data.orphans_purge(do_recursive=True)
    # File Browser stores a fixed-size byte array. A short path alone leaves
    # previous folder bytes after its NUL terminator in a .blend.
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == "FILE_BROWSER" and space.params:
                    space.params.directory = b"/"*1023
                    space.params.directory = b"//"
    s.render.filepath = "//frames/frame_"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=False, relative_remap=False)
    print("BUILT",target,flush=True)


def main():
    jobfile = Path(sys.argv[sys.argv.index("--")+1])
    job = json.loads(jobfile.read_text(encoding="utf-8"))
    dest = jobfile.parent
    mode = job["mode"]
    d = job["data"]
    if job["external"]:
        if mode != "render":
            raise ValueError("外部工程仅允许在内存中渲染")
        s = bpy.context.scene
        if not s.camera or s.camera.type != "CAMERA":
            raise ValueError("外部工程没有活动相机")
        if s.render.fps_base != 1.0 or s.frame_end < s.frame_start:
            raise ValueError("请先将 .blend 时间轴设为整数帧率，倍率为 1")
        if any(marker.camera for marker in s.timeline_markers):
            raise ValueError("检测到相机切换标记。请在副本中改为一台连续相机")
        if bpy.data.libraries or any(im.users and im.source in ('FILE','TILED','MOVIE','SEQUENCE')
                                     and not im.packed_file for im in bpy.data.images):
            raise ValueError("请先在 Blender 副本中将链接库本地化，并打包外部图片。视频贴图请先烘焙")
    else:
        s = scene.build(d, layout_only=mode=="proof")
    if mode == "build":
        save_clean_scene(s, dest)
        return
    w,h,samples = job["preset"]
    count = s.frame_end-s.frame_start+1
    s.render.engine = 'CYCLES'
    s.render.resolution_x, s.render.resolution_y = w,h
    s.render.resolution_percentage = 100
    s.render.pixel_aspect_x = s.render.pixel_aspect_y = 1
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.render.use_persistent_data = True
    s.render.use_border = s.render.use_sequencer = s.render.use_compositing = False
    s.render.use_multiview = s.render.use_stamp = False
    s.render.film_transparent = False
    s.render.use_file_extension = True
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGB'
    s.render.image_settings.color_depth = '8'
    s.render.image_settings.compression = 24
    s.render.use_overwrite = True
    s.render.use_placeholder = False
    device = configure_device(s, job["device"])
    config = dict(width=w, height=h, samples=samples, device=device, fps=s.render.fps,
                  first=s.frame_start, frames=count, blender=bpy.app.version_string)
    print("RENDER_CONFIG", config, flush=True)
    info = dest/"settings.json"
    if info.exists() and json.loads(info.read_text(encoding="utf-8")) != config:
        raise ValueError("实际设备或 Blender 版本变化，请换一个新的 --out")
    write_json(info,config)
    if mode == "proof":
        s.render.use_motion_blur = False
        tasks = [(f"{name}_{look}", frame, cam)
                 for name,cam in scene.proof_cameras(s,d)
                 for look,frame in [("clay",1),("color",s.frame_end)]]
        folder = dest/"proof"
    else:
        chosen = job["frames"] or list(range(1,count+1))
        if not all(1 <= i <= count for i in chosen):
            raise ValueError(f"输出帧号必须介于 1 和 {count} 之间")
        tasks = [(f"{i:06}",s.frame_start+i-1,s.camera) for i in chosen]
        folder = dest/"frames"
    folder.mkdir(exist_ok=True)
    made, skipped = [], 0
    for name,frame,cam in tasks:
        target = folder/(name+".png")
        if valid_png(target,w,h):
            skipped += 1
            continue
        start = time.monotonic()
        s.frame_set(frame)
        s.camera = cam
        temp = target.with_suffix(".part.png")
        s.render.filepath = str(temp)
        bpy.ops.render.render(write_still=True, scene=s.name)
        if not valid_png(temp,w,h):
            raise RuntimeError(f"写入不完整 {temp}")
        if target.exists():
            target.rename(target.with_suffix(f".bad-{time.time_ns()}.png"))
        temp.replace(target)
        made.append(name)
        print("SAVED", name, f"{time.monotonic()-start:.3f}s", flush=True)
    report = dict(config, written=len(made), reused=skipped, names=made)
    write_json(dest/"last_run.json", report)
    print("FRAMES_OK",len(made),"new",skipped,"reused",flush=True)


if __name__ == "__main__":
    main()
