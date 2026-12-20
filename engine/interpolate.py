"""Optional 2x RIFE adapter. No model downloads, no automatic installation."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess as sp
import tempfile

from engine import media, storage
from engine.plan import require


def chunks(count, segment):
    """Yield start offset, kept count, actual read count (one context frame)."""
    require(segment >= 2, "每段至少 2 帧")
    for start in range(0, count, segment):
        keep = min(count-start,segment)
        yield start,keep,min(count-start,keep+1)


def run(ff, source, dest, meta, args):
    rife = Path(media.executable("rife",args.rife))
    model = (args.model or rife.parent/"rife-v4.6").resolve()
    require(model.is_dir() and all((model/f).is_file() for f in ("flownet.bin","flownet.param")),
            "请指定带有 flownet.bin 和 flownet.param 的 rife-v4.6 模型目录")
    require(args.seconds in range(1,61), "分段秒数范围 1 到 60")
    n, fps = meta["frames"],int(meta["fps"])
    w, h = meta["width"],meta["height"]
    rate = fps*2
    storage.bind(dest,dict(action="interpolate",tool=storage.digest(__file__),
                          source=storage.digest(source), engine=storage.digest(rife),
                          model=[storage.digest(model/f) for f in ("flownet.bin","flownet.param")],
                          seconds=args.seconds, gpu=args.gpu, ffmpeg=media.version(ff)))
    parts = []
    for start,keep,read in chunks(n,max(2,fps*args.seconds)):
        target = dest/f"segment_{start:07}.mp4"
        receipt = target.with_suffix(".json")
        parts.append(target)
        if (target.is_file() and receipt.is_file()
                and storage.digest(target)==json.loads(receipt.read_text())["sha256"]):
            media.inspect_video(ff,target,keep*2,rate,(w,h),False)
            print("SEGMENT_REUSED",start,keep,flush=True)
            continue
        need = 3*w*h*(read*3+2)
        require(shutil.disk_usage(dest).free > need, f"临时空间不足，预留约 {need//2**20} MiB 或缩短 --seconds")
        with tempfile.TemporaryDirectory(dir=dest) as td:
            temp = Path(td)
            inp,out = temp/"in",temp/"out"
            inp.mkdir()
            out.mkdir()
            media.run(media.ff(ff)+["-ss",f"{start/fps:.9f}","-i",source,"-map","0:v:0","-an",
                "-frames:v",read,"-fps_mode","passthrough","-start_number","1",
                "-pix_fmt","rgb24","-compression_level","1",inp/"%06d.png"])
            require(len(list(inp.glob("*.png")))==read, f"分段 {start} 输入帧数不一致")
            # A final unpaired exposure must remain on screen for two frames.
            if read == 1:
                for j in (1,2):
                    shutil.copyfile(inp/"000001.png",out/f"{j:06}.png")
            else:
                sp.run([str(rife),"-i",str(inp),"-o",str(out),"-g",str(args.gpu),"-m",model.name,
                        "-n",str(read*2),"-j","2:2:2","-f","%06d.png"],cwd=model.parent,check=True)
            require(len(list(out.glob("*.png")))==read*2, f"分段 {start} RIFE 输出帧数错误")
            for i in range(1,keep*2+1):
                require(storage.valid_png(out/f"{i:06}.png",w,h),f"分段 {start} 的第 {i} 帧损坏")
            # The chosen RIFE CLI must preserve input at 1,3,5,..., including at joins.
            for k in sorted({0,keep//2,keep-1}):
                def pixels(p):
                    return sp.check_output(media.ff(ff)+["-i",str(p),"-f","rawvideo","-pix_fmt","rgb24","-"])
                require(pixels(inp/f"{k+1:06}.png")==pixels(out/f"{2*k+1:06}.png"),
                        f"RIFE 原帧位置不匹配，检查版本和 -n 行为。原片偏移 {start+k}")
            media.encode(ff,out/"%06d.png",target,rate,keep*2,w,h)
            storage.write_json(receipt,dict(start=start,read=read,kept=keep*2,sha256=storage.digest(target)))
            print("SEGMENT_OK",start,read,"=>",keep*2,flush=True)
    playlist = dest/"concat.txt"
    playlist.write_text("".join(f"file '{p.name}'\n" for p in parts),encoding="ascii")
    target = dest/"smooth.mp4"
    temp = target.with_suffix(".part.mp4")
    cmd = media.ff(ff)+["-f","concat","-safe","1","-i",playlist,"-i",source,
                       "-map","0:v:0","-c:v","copy","-map_metadata","-1","-map_chapters","-1"]
    if meta["audio"]:
        cmd += ["-map","1:a:0","-c:a","aac","-b:a","192k","-af",f"apad,atrim=end={n/fps}"]
    else:
        cmd += ["-an"]
    media.run(cmd+["-movflags","+faststart",temp])
    result = media.inspect_video(ff,temp,n*2,rate,(w,h),meta["audio"])
    temp.replace(target)
    return target,result
