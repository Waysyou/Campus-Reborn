# 后期 · 从一镜到底到手机短片

保留一条未经剪短的干净母片，再做短版。下列命令都从项目根目录运行，输入使用整数恒定帧率、偶数宽高的横向视频，音频为可选。文件名有空格时加引号。先用 `python campus.py verify media/courtyard.mp4 --count 360 --fps 30` 核对样片。已经有自己的母片时直接换输入路径。

## 一次体验动态变速

这条最短路径只用 Python 标准库和 FFmpeg。取随包 12 秒横版，按 9 秒曲线剪短，跟着左侧校名移动取景中心，随后回到雕塑和中轴。它使用就近取帧，输出 30 fps。

```text
python post.py cut media/courtyard.mp4 --curve examples/teaser.json --portrait examples/courtyard.json --score --out work/teaser
python campus.py verify work/teaser/portrait.mp4 --count 270 --fps 30
```

看 `work/teaser/timeline.csv` 的前后两行，确认输入从首帧走到末帧。去掉 `--portrait examples/courtyard.json` 并换新的 `--out`，可得到横版 `wide.mp4`。

## 希望更顺滑时

1. 准备本地的 `rife-ncnn-vulkan` 程序及其支持的 `rife-v4.6` 模型目录，里面应有 `flownet.bin`、`flownet.param`。工具不会联网或自动安装。可设置环境变量 `CAMPUS_RIFE` 为程序的完整路径，或在 interpolate 命令后加 `--rife "程序路径" --model "模型目录"`。没有该工具就跳过插帧。
2. 下面第一行是真正的二倍插帧。第二行用独立的 OpenCV 光流处理变速后落在小数帧的位置。只有 `--motion flow` 需要当前系统 Python 中的 numpy 和 opencv-python。想在独立环境准备时可用 `python -m venv .venv`，激活后执行 `python -m pip install numpy opencv-python`。用户不想安装时省略 `--motion flow`，默认 nearest 仍可运行。

```text
python post.py interpolate media/courtyard.mp4 --out work/smooth
python post.py cut work/smooth/smooth.mp4 --curve examples/teaser.json --motion flow --portrait examples/courtyard.json --score --out work/phone
python campus.py verify work/phone/portrait.mp4 --count 540 --fps 60
```

第一步 360 → 720 帧，12 秒不变。第二步 720 → 540 帧，9 秒。随包 [竖屏样片](../media/portrait.mp4) 由高清练习母片插帧、变速、跟随裁切后压缩得到。重复处理压缩样片时画质会略有不同。

**分段和接缝**　默认每 10 秒为一段。30 fps 时，中间每段读取 301 帧，RIFE 输出 602 帧，仅保留 600 帧。下一段从前一段多读的那张开始。最后一段按实际长度输出两倍帧数，孤立的末帧重复一次。每段检查原帧对齐和解码结果，写入分段记录，重跑相同命令会跳过有完整记录且校验通过的片段。最终音轨从输入取出后重新编码。`--seconds 3` 可以减小临时占用。默认 `--gpu 0`，按本地设备和工具能力选择。某些旧程序无法处理中文路径，必要时将工作副本放在短英文路径下。

## 复用《向光》的节奏

[完整变速表](../examples/timeline.csv) 对应一条 120 秒、60 fps 的母片。首列从 0 开始，和 Blender 从 1 开始的 PNG 编号相差一。`source_frame_0` 是小数采样位置，`speed` 是瞬时倍率。把表交给 AI 时先给文件路径，只读前后几行和当前问题秒数附近的行。

```text
python post.py cut work/long60/smooth.mp4 --curve cinema --motion flow --score --out work/short-wide
python post.py cut work/long60/smooth.mp4 --curve cinema --motion flow --portrait examples/long-flight.json --score --out work/short-phone
python campus.py verify work/short-wide/wide.mp4 --count 4320 --fps 60
```

- `steady` 保持时长和原速度。`cinema` 将时间缩至原来的约 60%，对于 120 秒正好是 72 秒。其他时长会整体缩放节奏并取最近的整数帧。只适合先试节奏，建议按自己的地标重新安排加速点。
- [teaser.json](../examples/teaser.json) 演示怎样定制。`seconds` 是短片时长，`keys` 每行写 [短版秒数, 过渡后的速度倍率, 过渡半宽秒数]。例如 [3.1,2,0.3] 表示 2.8 到 3.4 秒平滑变到二倍速。第一行时间与半宽都填 0。速度曲线积分必须覆盖整条原片，覆盖不对时脚本会告诉你实际秒数。
- 对称过渡不改变整段走过的距离。练习中三段二倍速的中心区间长 0.85、0.90 和 1.25 秒，其余为原速。9+0.85+0.90+1.25=12。想让主楼多停留一秒，可以把另一个跨区段的速度或持续时间相应提高。
- `--portrait` 读取完整的项目 JSON 中的 phone。时间是**变速前原片秒数**。比如校名出现在原片 2.87 秒，先将这一时刻的关注点定为 0.23。观察前后约半秒，设置逐渐靠近和离开的点。脚本按横版全高截取 9:16 再缩放，1080p 横版得到 1080×1920。裁切会损失横向信息，若两座楼必须同时出现，应重新调整三维相机或另留横版。
- `--motion nearest` 速度快，快速变速时有轻微步进。`flow` 在运动边缘可能重影，逐帧看电线、护栏、树叶和逆光边缘。如果有问题，先对比不插帧的原版，必要时用更高原生帧率渲染。

**配乐选择**　插帧保持时长，默认保留输入音轨。cut 的 steady 默认沿用音轨，变速时默认无声，以免画面和旧音乐错位。用 `--score` 加入本地程序合成的 80 BPM 四小节练习曲，或用 `--music work/mine/song.wav` 选择自己可用的乐曲。`--silent` 明确要求静音。正式音乐建议按新时长重排乐句，检查结尾、响度和音画关系。

**已验证范围**　本地实跑使用 RIFE NCNN Vulkan 20221029 Windows 版、rife-v4.6、OpenCV 5.0.0 和 NumPy 2.5.2。其他命令行版本如果改变 `-n` 输出语义或帧序，脚本会在检查分段时停止。此时保留母片，先回到基础路径。
