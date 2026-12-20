# Campus Reborn · 重建我的母校

**用 Blender 把自己的母校做成一镜到底的校园短片。** 这套工作流来自《向光》。从照片和手绘图开始，先核对俯视布局，再让白模逐渐显色，穿过校门、绕过地标、拉高回望整个校园。

**[下载 V1.0 完整包](https://github.com/Waysyou/Campus-Reborn/releases/download/v1.0.0/Campus-Reborn-1.0.0.zip)** · [直接复制提示词](#复制给-ai-的提示词) · [给 AI 的说明](AI_START.md) · [《向光》制作复盘](docs/CASE.md) · [全部下载](https://github.com/Waysyou/Campus-Reborn/releases/tag/v1.0.0)

从视频评论区过来的朋友，可以先看下面的六张示例图。下载包里有两套虚构校园的配置、可编辑的 Blender 示例工程和分阶段教程。原校的照片、原片和真实模型没有公开。

![六个真实示例渲染帧，白模俯瞰、颜色从校门展开、下降、林荫道、绕日晷及回望](media/contact.jpg)

[12 秒横版](media/courtyard.mp4) · [9 秒竖版](media/portrait.mp4) · [72 秒动态变速预演](https://github.com/Waysyou/Campus-Reborn/releases/download/v1.0.0/Campus-Reborn-72s-60fps.mp4) · [120 秒完整航线预演](https://github.com/Waysyou/Campus-Reborn/releases/download/v1.0.0/Campus-Reborn-120s-30fps.mp4) · [两分钟路线图](media/long-flight.svg)

## 先选一种用法

| 手里有什么 | 第一步 | 会得到什么 |
| --- | --- | --- |
| 一个能收文件的聊天 AI | 发 [说明 TXT](https://github.com/Waysyou/Campus-Reborn/releases/download/v1.0.0/AI_START.txt) 和 [单文件脚本](https://github.com/Waysyou/Campus-Reborn/releases/download/v1.0.0/single_file.py)，再复制下面的第一段话 | 素材清单、布局、可执行脚本和核对步骤 |
| 能操作本机的 AI | 让它从 [AGENTS.md](AGENTS.md) 和 [WORKFLOW.json](WORKFLOW.json) 开始 | 按任务读取文件，分别留存脚本、工程、渲染和验证记录 |
| 只有 Blender | 打开 [courtyard.blend](examples/courtyard.blend)，或交给 AI 修改 [独立脚本](examples/single_file.py) 开头的 PROJECT | 能修改的校园模型、相机和材质动画 |
| 已有自己的模型或视频 | 阅读 [工程接入](docs/PROJECT.md) 或 [后期](docs/POST.md) | 续渲、插帧、动态变速、手机跟随取景 |

## 复制给 AI 的提示词

### 用聊天 AI

先把 [AI_START.md](AI_START.md) 和 [单文件建模脚本](examples/single_file.py) 发给 AI。平台不收 `.md` 或 `.py` 时，可以把文件内容作为纯文本发过去。然后复制这段话。

```text
请完整阅读我提供的 Campus Reborn V1.0 工作流和建模脚本。

我希望你按照这套工作流，帮助我还原自己的母校，制作一条白模逐渐变为完整建模、穿越机视角一镜到底的校园视频。

接下来我会提供校园照片、航拍、走拍视频以及位置关系说明。

请先分析素材，建立校园空间关系，生成俯视布局和白模，等我确认后再进行建筑细化、材质、植被、光影、运镜和渲染。

如果你无法直接操作 Blender，请给我完整可执行的脚本，并指导我如何运行。每个阶段都要保留可修改的工程和进度记录。
```

第一轮可以只给一张总览、一段进校走拍和一张地标近照。没有航拍就画张草图，标出校门和几栋楼的位置。请避开人脸、车牌等个人信息。用 Blender 的「脚本编写」工作区打开 AI 改好的脚本，检查内容后再运行，另存 `.blend` 工程。

### 用 Codex 等能操作电脑的 AI

完整解压项目，用 AI 打开能看到 `campus.py` 的文件夹，再复制这段话。

```text
阅读 AGENTS.md、AI_START.md 和 WORKFLOW.json，先运行项目自带的完整示例，验证环境。然后按照该工作流，帮助我使用自己的素材重建校园。
```

这里的完整示例是 **12 秒的虚构校园短片**。第一次试跑无需准备自己的照片，也无需安装 AI 插帧工具。成功后查看 `work/demo-v1/film.mp4`。

### 中途换了 AI

每轮更新 [交接记录](examples/HANDOFF.md)，写清已经确认的部分、正在用的工程、上次成功的命令和下一步。把当前项目的 `HANDOFF.md`、`BRIEF.md`、`evidence.csv` 和对应的 `project.json` 或手改的 `.blend` 一起交给下一位 AI。只发空白模板无法恢复进度。

```text
先读我的 HANDOFF.md，核对记录里提到的文件、帧号和确认结果。从上次没完成的那一步继续，保留原工程和已经渲好的帧。缺少文件时先告诉我缺哪份。
```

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

## V1.0 实际验证结果

- **26 项自动测试全部通过**。在全新解压目录中重新生成了 12 秒视频。另换校名、楼层、建筑朝向和校门宽度，重新生成并打开了另一套布局的工程。
- **断点续渲实测**。人为截断三张测试帧中的一张，再次运行只补渲了损坏的一张，保留了另外两张。
- **两分钟环校试跑**。虚构校园「临风书院」以 640×360 预演画质完成 3600 帧母片（120 秒、30 fps）、7200 帧 AI 插帧版（120 秒、60 fps）和 4320 帧动态变速版（72 秒、60 fps）。
- **与《向光》对照**。按输出帧逐行比对 [4320 行变速表](examples/timeline.csv)，`speed` 列保留六位小数的值全部相同。`source_s` 列最大偏差为 0.000001 秒。这里比对的是镜头快慢节奏，示例的建筑和画面来自虚构校园。

实测环境为 Windows、Python 3.13.5、Blender 5.3.1、Cycles OptiX 和 FFmpeg 9.0.2。其他系统、软件版本及不同 AI 的执行能力尚未全部验证。仅凭几张照片无法保证实景级还原，建筑比例和遮挡需要你对照熟悉的校园反复确认。

想在自己的电脑上复核，可以照着 [验收手册](docs/ACCEPTANCE.md) 跑自动测试、损坏帧补渲和长片检查。

## 可以直接查的内容

- [分阶段提示词和四个真实返工案例](docs/PROMPTS.md)
- [《向光》制作复盘和 15 段镜头节奏](docs/CASE.md)
- [改学校、改路径、接入已有工程和断点续渲](docs/PROJECT.md)
- [插帧、120 秒剪到 72 秒、横竖版及配乐](docs/POST.md)
- [实拍对照、画面验收、报错处理和回归测试](docs/ACCEPTANCE.md)

## 授权与署名

- Python 代码（包括 `examples/single_file.py` 的代码部分）、构建和测试工具采用 [MIT](LICENSE)。
- 文档、提示词、工作流说明、项目模板、示例数据（含脚本中的 `PROJECT`）、虚构场景、示例图、示例视频及其中的原创配乐采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh-hans)，[完整许可文本](docs/LICENSE-CC-BY-4.0.txt) 已随包提供。
- 引用或改编示例时可参考这句署名，按实际情况写明改动。使用代码时请保留 MIT 许可声明。

> 《[Campus Reborn · 重建我的母校](https://github.com/Waysyou/Campus-Reborn)》由 Waysyou 创作，采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 授权。本版改动了校园布局和飞行路线。

以上授权仅涵盖本项目提供的对应内容。上蔡一高的私有模型、《向光》原片、个人照片、聊天记录、学生资料、第三方模型和软件均未打包。请在分享自己的作品前核对素材来源和可公开范围。
