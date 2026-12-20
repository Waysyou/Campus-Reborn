"""Open this file from Blender's Text Editor and press Run Script.

Builds a new scene and switches to it. Never deletes the existing scene, saves,
renders, downloads or installs anything. Edit PROJECT below for your own case.
"""
from pathlib import Path
import importlib
import sys
import bpy

PROJECT = "examples/courtyard.json"


def open_sample():
    raw = globals().get("__file__")
    editor = getattr(bpy.context, "space_data", None)
    if not raw or not Path(raw).is_file():
        raw = getattr(getattr(editor, "text", None), "filepath", "")
    root = Path(bpy.path.abspath(raw)).resolve().parent
    if not (root / "engine" / "scene.py").is_file():
        raise RuntimeError("请先完整解压项目，用 Blender 的文本编辑器打开根目录中的 open_in_blender.py")
    # Restore the host's module namespace even if another add-on also uses 'engine'.
    saved = {k:v for k,v in sys.modules.items() if k=="engine" or k.startswith("engine.")}
    for k in saved:
        sys.modules.pop(k)
    sys.path.insert(0, str(root))
    try:
        importlib.invalidate_caches()
        from engine import scene, plan
        d = plan.load(root / PROJECT)
        result = scene.build(d)
        print("CAMPUS_OK", result.name, len(result.objects), result.frame_end)
        return result
    finally:
        sys.path.remove(str(root))
        for k in list(sys.modules):
            if k=="engine" or k.startswith("engine."):
                sys.modules.pop(k)
        sys.modules.update(saved)


if __name__=="__main__":
    open_sample()
