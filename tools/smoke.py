"""Opt-in end-to-end check in a new directory. No downloads or external projects."""
import argparse
import json
from pathlib import Path
import subprocess as sp
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine import media, storage


def call(*args, bad=False, script="campus.py"):
    cmd = [sys.executable,script,*map(str,args)]
    print("RUN",*cmd[1:],flush=True)
    result = sp.run(cmd,cwd=ROOT,text=True,errors="replace",capture_output=True)
    if (result.returncode==0)==bad:
        raise RuntimeError(result.stdout[-1500:]+result.stderr[-1000:])
    events = [json.loads(line) for line in result.stdout.splitlines() if line.startswith('{"event"')]
    if not events:
        raise RuntimeError("缺少 CLI 结果 "+result.stdout[-1000:])
    print("  ",events[-1],flush=True)
    return events[-1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    args = parser.parse_args()
    base = args.directory.resolve()
    base.mkdir(parents=True,exist_ok=False)
    call("doctor")
    call("check")
    folder = base/"新学校 A"
    call("init",folder)
    p = folder/"project.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    data["title"] = "林间学院"
    data["sign"] = "GROVE"
    data["buildings"][0]["floors"] = 5
    data["buildings"][1]["yaw"] = 5
    data["gate"]["clear_width"] = 11.7
    data["reveal"] = [.1,1.1]
    data["seconds"] = 2
    for group in ("flight","phone"):
        for row in data[group]:
            row[0] /= 6
    storage.write_json(p,data)
    result = call("check","--project",p)
    assert result["frames"]==60 and result["gate_frame"]
    call("map","--project",p,"--file",base/"plan.svg")
    call("proof","--project",p,"--out",base/"proof")
    shots = list((base/"proof"/"proof").glob("*.png"))
    assert len(shots)==6 and all(storage.valid_png(x,640,360) for x in shots)
    call("build","--project",p,"--out",base/"edit")
    blend = base/"edit"/"scene.blend"
    before = storage.digest(blend)
    call("build","--project",p,"--out",base/"edit",bad=True)
    common = ["render","--blend",blend,"--quality","tiny","--out",base/"movie"]
    result = call(*common,"--frames","1,20,60")
    assert result["written"]==3
    frames = base/"movie"/"frames"
    good = frames/"000001.png"
    stamp = good.stat().st_mtime_ns
    # Only damage the disposable smoke test image we just created.
    (frames/"000020.png").write_bytes(b"simulated interrupted render")
    result = call(*common,"--frames","1,20,60")
    assert (result["written"],result["reused"])==(1,2)
    assert good.stat().st_mtime_ns==stamp and len(list(frames.glob("*.bad-*.png")))==1
    result = call(*common)
    assert result["frames"]==60 and not result["audio"] and result["seconds"]==2
    assert storage.digest(blend)==before
    again = call(*common)
    assert again["reused"]
    assert call("render","--project",p,"--quality","tiny","--out",base/"movie",bad=True)["event"]=="ERROR"
    video = base/"movie"/"film.mp4"
    call("verify",video,"--count",60,"--fps",30)
    call("verify",video,"--count",59,bad=True)
    cut = call("cut",video,"--out",base/"short","--curve","cinema","--portrait",p,script="post.py")
    assert cut["frames"]==36 and cut["height"]>cut["width"]
    blender = media.executable("blender")
    code = ("import bpy,runpy; s=bpy.context.scene; original=set(s.objects);"
            "runpy.run_path('open_in_blender.py',run_name='__main__');"
            "assert original==set(s.objects) and len(bpy.data.scenes)==2;"
            "assert bpy.context.scene.frame_end==360 and bpy.context.scene.camera;"
            "print('ORIGINAL_SCENE_KEPT')")
    media.run([blender,"--background","--factory-startup","--offline-mode","--disable-autoexec",
               "--python-exit-code","1","--python-expr",code])
    print("SMOKE_OK",base)


if __name__=="__main__":
    main()
