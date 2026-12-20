#!/usr/bin/env python3
"""Optional local interpolation and cinematic editing. See docs/POST.md."""
import argparse
from pathlib import Path
import sys
import subprocess as sp

from campus import emit
from engine import media, storage
from engine.plan import require


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="cmd",required=True)
    smooth = commands.add_parser("interpolate",help="RIFE 4.6 分段二倍插帧")
    cut = commands.add_parser("cut",help="连续变速或手机画幅，默认沿用原片速度")
    for sub in (smooth,cut):
        sub.add_argument("source",type=Path)
        sub.add_argument("--out",type=Path,required=True)
        sub.add_argument("--ffmpeg")
    smooth.add_argument("--rife")
    smooth.add_argument("--model",type=Path)
    smooth.add_argument("--gpu",type=int,default=0)
    smooth.add_argument("--seconds",type=int,default=10,help="分段时长，1 至 60 秒")
    cut.add_argument("--curve",default="steady",help="steady、cinema 或自定义曲线 JSON 路径")
    cut.add_argument("--portrait",type=Path,help="带有 phone 字段的项目 JSON，按原片秒数取景")
    cut.add_argument("--motion",choices=["nearest","flow"],default="nearest")
    audio = cut.add_mutually_exclusive_group()
    audio.add_argument("--music",type=Path)
    audio.add_argument("--score",action="store_true")
    audio.add_argument("--silent",action="store_true")
    args = p.parse_args()
    ff = media.executable("ffmpeg",args.ffmpeg)
    source, dest = args.source.resolve(),args.out.resolve()
    meta = media.inspect_video(ff,source)
    emit("SOURCE",**meta)
    require(meta["fps"].is_integer() and 1<=meta["fps"]<=120, "请先准备 1～120 fps 的整数恒定帧率视频")
    require(meta["width"]%2==0 and meta["height"]%2==0, "请先准备宽高均为偶数的视频")
    with storage.exclusive(dest):
        if args.cmd == "interpolate":
            from engine.interpolate import run
        else:
            from engine.cut import run
        path,result = run(ff,source,dest,meta,args)
        storage.write_json(dest/"video.json",dict(result,sha256=storage.digest(path)))
    emit("VIDEO_OK",file=str(path),**result)


if __name__=="__main__":
    try:
        main()
    except (ImportError, OSError, ValueError, sp.SubprocessError) as exc:
        emit("ERROR",reason=str(exc))
        sys.exit(2)
