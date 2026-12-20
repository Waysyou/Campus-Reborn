"""Produce a readable single-file Blender script from the same modules as the CLI."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT/"examples"/"single_file.py"


def make():
    intro = '''"""Campus Reborn 1.0 · 独立 Blender 练习
只需要这一个文件。在 Blender 的脚本编写工作区打开，阅读代码后运行。
在下方 PROJECT 中编辑 JSON。+Y 朝校内，+X 向右，+Z 向上。
场景只会新增，不会自动保存或渲染。切到相机视角，在第 1、147、214、360 帧按 F12。
此文件由 tools/standalone.py 生成，主项目内请优先维护 engine 目录下的模块。
来源 https://github.com/Waysyou/Campus-Reborn
Waysyou 的示例 PROJECT 数据按 CC BY 4.0 共享（https://creativecommons.org/licenses/by/4.0/）。
代码采用 MIT 许可，完整声明在文件末尾。
"""
import json

'''
    config = (ROOT/"examples"/"courtyard.json").read_text(encoding="utf8").strip()
    output = [intro+"PROJECT = json.loads(r'''"+config+"''')"]
    for name in ("plan","geometry","daylight","architecture","garden","scene"):
        code = (ROOT/"engine"/(name+".py")).read_text(encoding="utf8")
        code = re.sub(r"(?m)^from (?:engine|__future__)[^\n]*\n","",code)
        if name=="plan":
            code = code[code.index("BAY = "):]
            code = code[:code.index("def load(")]+code[code.index("def validate("):]
        if name=="scene":
            code = code[:code.index("def proof_cameras(")]
            code = re.sub(r"\b(?:architecture|daylight|garden|plan)\.","",code)
        output.append("# --- "+name+" ---\n"+code.strip())
    output.append('if __name__ == "__main__":\n    validate(PROJECT)\n    school = build(PROJECT)\n'
                  '    print("CAMPUS_OK", school.name, len(school.objects), school.frame_end)\n')
    license_text = (ROOT/"LICENSE").read_text(encoding="utf8").strip()
    output.append("\n".join(("# "+line).rstrip() for line in license_text.splitlines())+"\n")
    result = "\n\n\n".join(output)
    compile(result,str(TARGET),"exec")
    return result


if __name__=="__main__":
    with TARGET.open("x",encoding="utf8",newline="\n") as f:
        f.write(make())
    print(TARGET)
