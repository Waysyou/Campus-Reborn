"""Build the release ZIP from an explicit allowlist. No git history or user projects."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from engine import VERSION
from engine.plan import require
from tools.standalone import make

BASE = "Campus-Reborn-"+VERSION
GROUPS = {
    "": ".gitattributes .gitignore AGENTS.md README.md AI_START.md WORKFLOW.json campus.py open_in_blender.py post.py LICENSE",
    "docs": "ACCEPTANCE.md CASE.md POST.md PROJECT.md PROMPTS.md LICENSE-CC-BY-4.0.txt",
    "engine": "__init__.py architecture.py blender_task.py cut.py daylight.py garden.py geometry.py interpolate.py layout.py media.py plan.py scene.py score.py speed_map.py storage.py",
    "examples": "BRIEF.md HANDOFF.md evidence.csv courtyard.json long-flight.json teaser.json single_file.py timeline.csv courtyard.blend",
    "media": "contact.jpg courtyard.mp4 portrait.mp4 courtyard.svg long-flight.svg",
    "tests": "test_workflow.py test_package.py",
    "tools": "smoke.py standalone.py package.py",
}
FILES = sorted((Path(folder)/name).as_posix() for folder,items in GROUPS.items() for name in items.split())


def check():
    """Catch broken links and machine paths before bundling the curated sample."""
    project = json.loads((ROOT/"WORKFLOW.json").read_text(encoding="utf-8"))
    require(project["version"]==VERSION,"版本不一致")
    require((ROOT/"examples/single_file.py").read_text(encoding="utf8")==make(),"独立脚本与源文件不一致")
    for route in project["routes"].values():
        require(all(k in project["stages"] for k in route),"找不到工作流阶段")
    for step in project["stages"].values():
        for rel in step["read"]:
            require(rel in FILES,f"工作流缺少 {rel}")
    for name in FILES:
        p = ROOT/name
        require(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(ROOT),f"检查文件 {name}")
        data = p.read_bytes()
        require(data, f"空文件 {name}")
        if p.suffix in (".mp4",".jpg",".blend"):
            ascii_paths = re.findall(rb"[A-Za-z]:[\\/][a-zA-Z0-9_-]{3,}[\\/]",data)
            require(not ascii_paths, f"检测到机器路径 {name}")
        else:
            text = data.decode("utf-8-sig")
            require(not re.search(r"(?i)(?:[a-z]:[\\/](?:users|temp|program files)|/home/[^ /]+/|wxid_[a-z0-9]{7,})",text),f"检查本机路径 {name}")
            if p.suffix==".md":
                for ref in re.findall(r"\]\(([^)]+)\)",text):
                    if ref.startswith(("https://","#")):
                        continue
                    dest = (p.parent/ref.split("#")[0]).resolve()
                    rel = dest.relative_to(ROOT).as_posix()
                    require(rel in FILES or any(f.startswith(rel+"/") for f in FILES),
                            f"文档链接未打包 {name} -> {ref}")
    return len(FILES)


def build(dest):
    check()
    dest.mkdir(exist_ok=True,parents=True)
    target = dest/(BASE+".zip")
    require(not target.exists(),"已存在同名包，请先选择新的输出目录")
    with zipfile.ZipFile(target,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name in FILES:
            data = (ROOT/name).read_bytes()
            info = zipfile.ZipInfo(BASE+"/"+name,date_time=(2026,1,1,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644<<16
            z.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(target) as z:
        require(len(z.namelist())==len(FILES) and z.testzip() is None,"压缩包检查失败")
    sha = hashlib.sha256(target.read_bytes()).hexdigest()
    target.with_suffix(".zip.sha256").write_text(sha+"  "+target.name+"\n",encoding="ascii")
    print("PACKAGE_OK",len(FILES),target.stat().st_size,sha,target)


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("destination",type=Path)
    build(p.parse_args().destination)
