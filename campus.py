#!/usr/bin/env python3
"""Campus Reborn 1.0. A local CLI for the AI and its human collaborator."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess as sp
import sys

from engine import VERSION, media, plan, score, storage

ROOT = plan.ROOT
PRESETS = {"tiny":[320,180,2], "preview":[640,360,4], "hd":[1280,720,16],
           "master":[1920,1080,48]}


def emit(event, **kwargs):
    print(json.dumps(dict(event=event,**kwargs),ensure_ascii=False),flush=True)


def parser():
    top = argparse.ArgumentParser(description=__doc__)
    top.add_argument("--version", action="version", version=VERSION)
    commands = top.add_subparsers(dest="command",required=True)
    pre = commands.add_parser("doctor",help="检查本地工具，不安装或下载")
    pre.add_argument("--blender")
    pre.add_argument("--ffmpeg")
    new = commands.add_parser("init",help="创建独立案例和取证表")
    new.add_argument("directory",type=Path)
    check = commands.add_parser("check",help="检查布局配置和每一帧的近似航线")
    check.add_argument("--project",type=Path,default=plan.DEFAULT)
    layout = commands.add_parser("map",help="生成可在浏览器打开的带航线平面图")
    layout.add_argument("--project",type=Path,default=plan.DEFAULT)
    layout.add_argument("--file",type=Path,default=Path("work/layout.svg"))
    inspect = commands.add_parser("verify",help="完整解码视频并核对规格")
    inspect.add_argument("path",type=Path)
    inspect.add_argument("--ffmpeg")
    inspect.add_argument("--fps",type=float)
    inspect.add_argument("--count",type=int)
    for command, helptext in [
        ("build","生成可编辑 .blend，无渲染"),
        ("proof","俯视、进校、回望，每个角度各出白模和彩色图"),
        ("demo","用内置样例渲染 12 秒短片和原创配乐"),
        ("render","渲染自定义 JSON 或已有 .blend，可断点继续")]:
        p = commands.add_parser(command,help=helptext)
        p.add_argument("--blender", help="Blender 可执行文件")
        p.add_argument("--out",type=Path,default=Path("work")/command)
        if command != "demo":
            group = p.add_mutually_exclusive_group(required=command=="render")
            group.add_argument("--project",type=Path)
            if command=="render":
                group.add_argument("--blend",type=Path,help="自己的已打包、已设相机工程")
        if command=="build":
            continue
        p.add_argument("--quality",choices=PRESETS,default="preview")
        p.add_argument("--device",choices=["auto","cpu","optix","cuda","hip","metal","oneapi"],default="auto")
        if command in ("demo","render"):
            p.add_argument("--frames",help="只测指定输出帧，例如 1,147,360。帧号从 1 开始")
            p.add_argument("--ffmpeg")
            audio = p.add_mutually_exclusive_group()
            audio.add_argument("--music",type=Path,help="用自己的音轨替换配乐")
            audio.add_argument("--silent",action="store_true",help="无声输出")
            audio.add_argument("--score",action="store_true",help="使用 12 秒循环的练习配乐")
    return top


def init_project(folder):
    folder.mkdir(parents=True,exist_ok=False)
    (folder/"references").mkdir()
    shutil.copyfile(plan.DEFAULT,folder/"project.json")
    for name in ("evidence.csv","BRIEF.md","HANDOFF.md"):
        shutil.copyfile(ROOT/"examples"/name,folder/name)
    emit("PROJECT_CREATED",directory=str(folder),status="sample_only",
         next="先填 BRIEF.md 与 evidence.csv。替换默认布局和路线再运行 check")


def doctor(args):
    missing = []
    reports = {}
    for kind in ("blender","ffmpeg"):
        try:
            exe = media.executable(kind,getattr(args,kind))
            label = media.version(exe)
            if kind=="ffmpeg":
                codecs = sp.check_output([exe,"-hide_banner","-encoders"],stderr=sp.STDOUT)
                plan.require(b"libx264" in codecs and b" aac " in codecs, "需要 libx264 和 AAC 编码器")
            reports[kind] = {"file":exe,"version":label}
        except (ValueError,OSError,sp.SubprocessError) as e:
            reports[kind] = {"problem":str(e)}
            missing.append(kind)
    emit("DOCTOR",version=VERSION,python=sys.version.split()[0],tools=reports,missing=missing)
    return 1 if missing else 0


def render_job(args):
    mode = "render" if args.command=="demo" else args.command
    blend = getattr(args,"blend",None)
    if blend:
        blend = blend.resolve()
        plan.require(blend.is_file() and blend.suffix.lower()==".blend","需要已保存的 .blend 文件")
        d = None
    else:
        d = plan.load(getattr(args,"project",None) or plan.DEFAULT)
        if mode == "proof":
            emit("LAYOUT_ONLY",buildings=len(d["buildings"]),flight_checked=False)
        else:
            emit("PLAN_OK",**plan.inspect_route(d))
    blender = media.executable("blender",args.blender)
    folder = args.out.resolve()
    selected = getattr(args,"frames",None)
    frames = sorted(set(int(x) for x in selected.split(","))) if selected else []
    if d and frames:
        plan.require(1<=frames[0]<=frames[-1]<=round(d["fps"]*d["seconds"]), "请检查输出帧号")
    video = mode=="render" and not frames
    music = getattr(args,"music",None)
    demo_score = (args.command=="demo" or getattr(args,"score",False)) and not (
        music or getattr(args,"silent",False))
    if music:
        plan.require(music.is_file(),f"音频不存在 {music}")
    if video:
        ffmpeg = media.executable("ffmpeg",args.ffmpeg)
    job = dict(mode=mode, data=d, external=bool(blend),
               preset=PRESETS[getattr(args,"quality","preview")], device=getattr(args,"device","auto"))
    code = {n:storage.digest(ROOT/"engine"/(n+".py")) for n in
            ("plan","blender_task","scene","geometry","daylight","garden","architecture")}
    manifest = dict(version=VERSION, blender=media.version(blender), job=job, engine=code,
                    source=storage.digest(blend) if blend else None)
    with storage.exclusive(folder):
        storage.bind(folder,manifest)
        request = folder/"job.json"
        storage.write_json(request,dict(job,frames=frames))
        cmd = [blender,"--background","--factory-startup","--offline-mode","--disable-autoexec"]
        if blend:
            cmd.append(str(blend))
        cmd += ["--python-exit-code","1","--python",str(ROOT/"engine"/"blender_task.py"),"--",str(request)]
        emit("START",mode=mode,out=str(folder),frames=frames or "all")
        media.run(cmd)
        if mode=="build":
            plan.require((folder/"scene.blend").is_file(),"Blender 未写入场景")
            emit("BLEND_OK",file=str(folder/"scene.blend"))
            return
        result = json.loads((folder/"last_run.json").read_text(encoding="utf-8"))
        emit("FRAMES_OK",**{k:v for k,v in result.items() if k!="names"})
        if not video:
            return
        n,fps = result["frames"],result["fps"]
        path = folder/"film.mp4"
        audio_id = storage.digest(music) if music else storage.digest(Path(score.__file__)) if demo_score else None
        previous = folder/"video.json"
        if path.exists() and previous.exists():
            info = json.loads(previous.read_text(encoding="utf-8"))
            plan.require(info["audio_id"]==audio_id,"音轨已变，请使用新 --out，避免覆盖已有成片")
            if not result["written"] and info.get("sha256")==storage.digest(path):
                report = media.inspect_video(ffmpeg,path,n,fps,(result["width"],result["height"]),bool(audio_id))
                emit("VIDEO_OK",file=str(path),reused=True,**report)
                return
        if demo_score:
            music = folder/"score.wav"
            score.compose(music,n/fps)
        report = media.encode(ffmpeg,folder/"frames"/"%06d.png",path,fps,n,
                              result["width"],result["height"],music)
        storage.write_json(previous,dict(report,audio_id=audio_id,sha256=storage.digest(path)))
        emit("VIDEO_OK",file=str(path),reused=False,**report)


def main(argv=None):
    args = parser().parse_args(argv)
    if args.command=="doctor":
        return doctor(args)
    if args.command=="init":
        init_project(args.directory)
    elif args.command=="check":
        emit("PLAN_OK", **plan.inspect_route(plan.load(args.project)))
    elif args.command=="map":
        from engine.layout import draw
        plan.require(args.file.suffix.lower()==".svg","平面图文件请用 .svg 后缀")
        content = draw(plan.load(args.project))
        args.file.parent.mkdir(parents=True,exist_ok=True)
        with args.file.open("x",encoding="utf-8",newline="\n") as f:
            f.write(content)
        emit("LAYOUT_OK",file=str(args.file),flight_checked=False)
    elif args.command=="verify":
        ff = media.executable("ffmpeg",args.ffmpeg)
        emit("VIDEO_OK",**media.inspect_video(ff,args.path,args.count,args.fps))
    else:
        render_job(args)
    return 0


if __name__=="__main__":
    try:
        sys.exit(main())
    except (OSError,ValueError,sp.SubprocessError) as exc:
        emit("ERROR",reason=str(exc))
        sys.exit(2)
