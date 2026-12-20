# Campus Reborn · 重建我的母校

**把照片、手绘图和一段校门走拍，变成可在 Blender 里继续改的校园穿越短片。** 这是《向光》制作过程整理出的工作流，附两套虚构校园、逐阶段提示词、可执行脚本和原片变速时间表。

[把这份文件给 AI](AI_START.md) · [看 12 秒横版](media/courtyard.mp4) · [看 9 秒竖版](media/portrait.mp4) · [打开示例工程](examples/courtyard.blend) · [看两分钟路线](media/long-flight.svg)

![六个真实示例渲染帧，白模俯瞰、颜色从校门展开、下降、林荫道、绕日晷及回望](media/contact.jpg)

## 先选一种用法

| 手里有什么 | 第一步 | 会得到什么 |
| --- | --- | --- |
| 一个能收文件的聊天 AI | 发 [AI_START.md](AI_START.md) 和下面这段话 | 素材清单、布局、可执行脚本和核对步骤 |
| 能操作本机的 AI | 让它从 [AGENTS.md](AGENTS.md) 和 [WORKFLOW.json](WORKFLOW.json) 开始 | 按任务读取文件，分别留存脚本、工程、渲染和验证记录 |
| 只有 Blender | 打开 [courtyard.blend](examples/courtyard.blend)，或交给 AI 修改 [独立脚本](examples/single_file.py) 开头的 PROJECT | 能修改的校园模型、相机和材质动画 |
| 已有自己的模型或视频 | 阅读 [工程接入](docs/PROJECT.md) 或 [后期](docs/POST.md) | 续渲、插帧、动态变速、手机跟随取景 |

> 请先读 AI_START.md。我想把【学校或地点】做成白模逐渐上色、从校门飞进去、最后拉高回望的连续短片。最想认出来的是【三个地方】。我能给你【现有素材】。请先列出你能看到的证据，再交一张标方向的平面图和俯视、入校、回望三张白模。等我确认后再做精细建模。没有本机执行权限时，给我能运行的脚本，并标出哪些步骤尚未执行。

**发给只会聊天的 AI**　如果它无法解压 ZIP，可以把 [独立说明](AI_START.md) 和 [单文件脚本](examples/single_file.py) 单独发给它。直接让它返回改好的 PROJECT，不需要从头抄写整段代码。用 Blender 脚本编写工作区打开改后的文件，检查内容，运行脚本，另存工程。按空格看相机运动，按 F12 对照当前帧。

## 在自己的电脑上跑一次

完整解压，进入能看到 `campus.py` 的文件夹，在终端运行下面三行。命令使用系统 Python 3.10+，实测环境为 Windows、Python 3.13.5、Blender 5.3.1、FFmpeg 9.0.2。基础流程只用标准库和 Blender 内置模块，FFmpeg 需含 libx264 和 AAC。工具和模型权重需自行准备。

```text
python campus.py doctor
python campus.py check
python campus.py demo --out work/demo-v1
```

完成后打开 `work/demo-v1/film.mp4`，预期 640×360、30 fps、360 帧、12 秒，有音乐。用 `python campus.py verify work/demo-v1/film.mp4 --count 360 --fps 30` 完整解码。随包视频来自高清渲染后压缩，默认预览画质较低。想先测四帧，可在 demo 命令末尾添加 `--frames 1,147,214,360`，去掉该参数再跑即可接着渲。

**工具找不到时**，用终端环境变量指定已安装的程序。把引号里的例子替换成自己的真实路径。Windows 用户也可以用 `py -3` 替代 `python`。

```powershell
$env:CAMPUS_BLENDER = 'D:\Apps\Blender\blender.exe'
$env:CAMPUS_FFMPEG = 'D:\Apps\ffmpeg\bin\ffmpeg.exe'
python campus.py doctor
```

macOS 或 Linux 可以在当前终端设置 `export CAMPUS_BLENDER="/path/to/blender"` 和 `export CAMPUS_FFMPEG="/path/to/ffmpeg"`。本次只在 Windows 实跑。若没安装系统 Python，先用 Blender 文本编辑器打开根目录的 `open_in_blender.py` 运行，脚本会新增一个场景，保留原场景。只想观察示例时无需执行脚本。

## 换成自己熟悉的学校

1. 运行 `python campus.py init work/mine`，把已获许可的参考图放在 `work/mine/references/`，填写项目卡和证据表。内置模型根据 JSON 生成。照片由你和 AI 判读，程序不会自动把照片重建为实景。
2. 让 AI 先改 `work/mine/project.json` 里的楼、门和道路，再运行 `python campus.py map --project work/mine/project.json --file work/mine/plan-01.svg`。用浏览器打开 SVG。+Y 是朝校内，橙线是路线投影。看过布局再检查高度。
3. 运行 `python campus.py proof --project work/mine/project.json --out work/proof-01`，在 `work/proof-01/proof/` 对照三对图片。交给用户看白模时选以 `_clay.png` 结尾的三张。
4. 调整相机后用 `python campus.py check --project work/mine/project.json` 检查轨迹。再执行 `python campus.py build --project work/mine/project.json --out work/model-01`，打开 `work/model-01/scene.blend`。手工改过的工程请另存，后续渲染使用 `--blend`。
5. 每轮把素材依据、改动、未确认处、当前文件和下一个命令写回 `work/mine/HANDOFF.md`。换一个 AI 时连同项目卡一起交接。

**两个练习的分工**　[风过中庭](examples/courtyard.json) 用 12 秒练白模上色、进门和绕地标。[临风书院](examples/long-flight.json) 用 120 秒走完七栋楼、篮球场和田径场。长片先按 [分段验收](docs/ACCEPTANCE.md) 试帧，避免一上来就跑 3600 帧。两套练习都采用可快速修改的几何模型。要达到实景质感，需要按参考重新做建筑、近景植被、材质和光照。

## 可以直接查的内容

- [分阶段提示词和四个真实返工案例](docs/PROMPTS.md)
- [《向光》制作复盘和 15 段镜头节奏](docs/CASE.md)
- [改学校、改路径、接入已有工程和断点续渲](docs/PROJECT.md)
- [插帧、120 秒剪到 72 秒、横竖版及配乐](docs/POST.md)
- [实拍对照、画面验收、报错处理和回归测试](docs/ACCEPTANCE.md)

**材料范围**　包内提供整理后的方法、脚本、虚构场景、示例音乐与视频。上蔡一高的私有模型、原片、个人照片、聊天记录、真实学生信息、第三方资产和程序均未打包。发布自己的版本前检查素材来源、可分享范围和个人信息。当前为本地 V1.0 审阅稿，公开授权以作者最终确认的许可证为准。
