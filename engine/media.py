"""Local tools, frame-accurate FFmpeg encoding and full decode verification."""
from __future__ import annotations

import os
from pathlib import Path
import re
import shutil
import subprocess as sp
import sys

from engine.plan import require


def executable(kind, given=None):
    name = {"blender": "blender", "ffmpeg": "ffmpeg", "rife": "rife-ncnn-vulkan"}[kind]
    key = "CAMPUS_"+kind.upper()
    explicit = given or os.environ.get(key)
    candidates = [str(explicit)] if explicit else [name]
    if not explicit and kind == "blender":
        if os.name == "nt":
            drive = Path(os.environ.get("SystemDrive","C:")+"/")
            base = Path(os.environ.get("ProgramFiles",drive/"Program Files"))
            candidates += sorted((base/"Blender Foundation").glob("Blender */blender.exe"),reverse=True)
            candidates.append(Path(os.environ.get("ProgramFiles(x86)",drive/"Program Files (x86)"))
                              /"Steam/steamapps/common/Blender/blender.exe")
        elif sys.platform == "darwin":
            candidates.append("/Applications/Blender.app/Contents/MacOS/Blender")
    for c in candidates:
        found = shutil.which(str(c))
        if found:
            return str(Path(found).resolve())
    raise ValueError(f"找不到 {name}，请设置 {key} 或传入 --{kind} 可执行文件路径")


def version(tool):
    flag = "--version" if "blender" in Path(tool).stem.lower() else "-version"
    s = sp.check_output([tool,flag],stderr=sp.STDOUT,encoding="utf-8",errors="replace",timeout=40)
    return s.splitlines()[0]


def run(args):
    sp.run([str(arg) for arg in args], check=True)


def ff(tool):
    return [tool,"-nostdin","-hide_banner","-loglevel","error","-xerror","-y"]


def video_args(fps, crf=16):
    return ["-c:v","libx264","-pix_fmt","yuv420p","-crf",str(crf),"-preset","medium",
            "-g",str(fps*2),"-threads","6","-map_metadata","-1","-map_chapters","-1",
            "-movflags","+faststart","-colorspace","bt709","-color_trc","bt709",
            "-color_primaries","bt709","-color_range","tv"]


def inspect_video(tool, path, expected=None, fps=None, shape=None, audio=None):
    """Decode all video frames and any audio. Never trust only a container's duration."""
    path = Path(path)
    require(path.is_file(), f"找不到视频 {path}")
    proc = sp.run([tool,"-nostdin","-hide_banner","-nostats","-loglevel","info","-xerror",
                   "-progress","pipe:1","-i",str(path),"-map","0:v:0","-map","0:a:0?",
                   "-fps_mode","passthrough","-f","null","-"],
                  capture_output=True,text=True,encoding="utf-8",errors="replace")
    require(proc.returncode == 0, "解码失败 "+proc.stderr[-750:])
    lines = proc.stderr.split("Stream mapping:")[0].splitlines()
    meta = next((v for v in lines if "Video:" in v),"")
    size = re.search(r"\b(\d{2,6})x(\d{2,6})\b",meta)
    rate = re.search(r"([\d.]+)\s+fps\b",meta)
    counts = re.findall(r"(?m)^frame=\s*(\d+)",proc.stdout)
    require(size and rate and counts and "progress=end" in proc.stdout, "无法读取视频参数 "+meta)
    actual = int(counts[-1])
    w,h = map(int,size.groups())
    r = float(rate.group(1))
    has_sound = any("Audio:" in v for v in lines)
    require(actual>0 and r>0, "视频没有可用帧")
    require(expected is None or actual==expected, f"应有 {expected} 帧，解码得到 {actual}")
    require(fps is None or abs(r-fps)<.001, f"期望 {fps} fps，实际 {r}")
    require(shape is None or (w,h)==tuple(shape), f"输出尺寸不匹配 {w}x{h}")
    require(audio is None or has_sound==audio, "音轨与预期不匹配")
    return dict(width=w,height=h,frames=actual,fps=r,seconds=round(actual/r,6),audio=has_sound)


def encode(tool, pattern, target, fps, n, w, h, music=None):
    # Bound the input by time, rather than -frames:v, so AAC gets its final samples.
    duration = str(n/fps)
    args = ff(tool)+["-framerate",fps,"-start_number","1","-t",duration,"-i",pattern]
    if music:
        require(Path(music).is_file(), f"找不到配乐 {music}")
        args += ["-i",music,"-map","0:v:0","-map","1:a:0","-c:a","aac","-b:a","192k",
                 "-af",f"apad,atrim=end={duration},afade=t=out:st={max(0,n/fps-.35)}:d=0.35"]
    else:
        args += ["-map","0:v:0","-an"]
    args += ["-vf","scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p",
             "-t",duration]+video_args(fps)
    tmp = target.with_suffix(".part.mp4")
    run(args+[tmp])
    report = inspect_video(tool,tmp,n,fps,(w,h),bool(music))
    tmp.replace(target)
    return report
