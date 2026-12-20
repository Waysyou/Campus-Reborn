# 交给别人前，先看这几处

## 三种不同的“通过”

- **逻辑通过**　`PLAN_OK` 表明字段、时间和部分相机近似碰撞检查通过。`LAYOUT_OK` 只说明平面图写入成功。它们都无法证明学校真的长这样。
- **生成通过**　`FRAMES_OK` 给出实际选择的设备、写入和复用的帧数。`VIDEO_OK` 代表 FFmpeg 已完整解码所选视频流和可选音轨，返回画面宽高、视频帧数、名义帧率、按帧数计算的秒数及音轨是否存在。不能据此判断配乐合适或没有闪烁。
- **画面通过**　需要在真实播放速度和慢放下查看门口、近树、过桥、转弯和结尾。请熟悉这个地方的人按「第一眼认出哪儿、哪里最不像、哪个细节最重要」反馈。

## 练习版的检查卡

| 何时看 | 检查什么 | 失败后先查什么 |
| --- | --- | --- |
| 白模首帧 | 俯视可辨道路、楼体、树列和雕塑 | 阴影方向、正面朝向、相机焦距 |
| 约 1.5 秒 | 校门附近有颜色，远处仍为浅色 | 世界位置遮罩是否接入所有材质 |
| 约 3 秒 | 横版左侧的 LUMEN 可读，白条横跨行进方向 | 临近树冠、门墙布局和取景 |
| 第 147 帧 | 穿过校门后能顺着大道看见日晷 | 门柱净宽、轨迹、侧倾与相机高度 |
| 第 214 帧 | 日晷双环完整，随相机转动有前后视差 | 注视点、金属反射、相机离地标的距离 |
| 第 360 帧 | 能辨出五栋楼、球场与跑道 | 拉升幅度、偏航、焦距与画面裁切 |
| 9 秒竖版的约第 2 秒 | 校名先入画，随后视线平滑回到主路 | 对照变速时间表，phone 使用原片秒数 |

## 两分钟的完整练习

[环校平面图](../media/long-flight.svg) · [七栋楼与相机关键点](../examples/long-flight.json)

先运行前两行。第三行只渲指定关键帧，先看结果，得到使用者同意后再运行第四行。第四行会启动完整的 3600 帧渲染。可增加 `--quality tiny` 加快测试，但请同时给第三、四行指定该画质并另选一个空目录。不要将不同画质写进同一个目录。

```text
python campus.py check --project examples/long-flight.json
python campus.py proof --project examples/long-flight.json --out work/long-proof
python campus.py render --project examples/long-flight.json --frames 1,120,360,527,780,1010,1280,1550,1850,2160,2490,2690,2970,3150,3600 --out work/long
python campus.py render --project examples/long-flight.json --out work/long --score
python campus.py verify work/long/film.mp4 --count 3600 --fps 30
```

- 0～17 秒先看白模、校名和过街方向。第 527 帧相机进入校门，树冠不应堵住主路。
- 17～35 秒沿主路贴近地标，从一侧绕到背后。看日晷底座和环是否被截断，注意侧倾角的连续性。
- 35～62 秒转去教学区和球场。核对大约 40 秒的树冠遮挡与 50 秒的屋檐掠过，使用逐帧检查确认镜头没有穿过树或楼。
- 62～90 秒俯瞰后降低，穿行在建筑之间。核对入口是否位于相机转向的一侧，画面边缘的栏杆有没有闪动。
- 90～120 秒经过跑道和两栋宿舍，从校区另一侧回望。核对是否真的出现两栋楼，并在结尾留出完整校园轮廓。

如果本机已经准备好 RIFE 4.6、NumPy 和 OpenCV，可以继续运行下列命令。若只有 FFmpeg，直接对 `work/long/film.mp4` 使用 `cut --curve cinema`，剪后为 2160 帧、30 fps、72 秒。更多配置见 [后期手册](POST.md)。

```text
python post.py interpolate work/long/film.mp4 --out work/long60
python campus.py verify work/long60/smooth.mp4 --count 7200 --fps 60
python post.py cut work/long60/smooth.mp4 --curve cinema --motion flow --score --out work/short-wide
python campus.py verify work/short-wide/wide.mp4 --count 4320 --fps 60
```

## 快速排错

| 现象 | 处理方法 |
| --- | --- |
| 聊天 AI 看不到压缩包里面的文件 | 单独发 AI_START.md 和一两张必要的参考图。让它列出能读到的内容，再选脚本或文字交付 |
| `No module named bpy` | 用系统 Python 运行 campus.py。单文件的 single_file.py 要从 Blender 自己的文本编辑器运行 |
| Blender 的实体视图一直是彩色 | 用 F12 看第 1、45、147 帧，检查渲染结果。实体预览不计算材质动画 |
| 缺少 FFmpeg 或编码器 | 运行 doctor，检查可执行文件路径、libx264 和 AAC。情况未解决时仍可以 build、proof 或输出指定帧 |
| 报错进入楼体、轨迹触地 | 查看出错秒数前后两行的相机、目标和时间间隔。检查坐标轴，尤其是把图片向下的像素 y 换成朝内的 +Y |
| 设备不支持或显存不足 | 用新目录和 `--device cpu --quality tiny --frames 1` 单帧测试。先解决问题再决定是否长渲 |
| 同目录被拒绝或输出旧画面 | 检查是否还有进程在写入，核对 manifest、settings 和外部工程版本。不删除原目录，选新目录对比 |
| 插帧接缝跳一下 | 先看母片的同一位置，核对工具帧号和输入帧是否对齐，逐帧检查分段前后五帧 |
| 变速后没有声音 | 非 steady 曲线默认不沿用原音乐。使用新输出目录并添加 `--score` 或自己的 `--music` |
| 发布前检查 | 删除敏感信息只在分享副本中进行。原视频、学生人脸、车牌、账号、学校内部信息、未获许可的音乐和模型不随包发送 |

## 可重做的验证

```text
python -m unittest discover -s tests -v
python tools/smoke.py work/check-01
```

第一行只用标准库，检查配置、路线、变速积分、SVG、取景、PNG、目录保护和音乐。第二行会实际调用 Blender 和 FFmpeg，只在一个不存在的新目录内创建临时项目。脚本改变主楼层数、校名、角度、门宽和时长，输出六张检查图，保存并重开工程，模拟测试帧写入中断，验证仅补一张坏帧、源文件不变、缓存不混用及竖版输出。它不会损坏你的工程。重复试跑请使用新的目录。

**本次本机实测**　Windows，Python 3.13.5，Blender 5.3.1，Cycles OptiX，FFmpeg 9.0.2。虚构短场景的 .blend 重新打开为 95 个对象、360 帧和一台活动飞行相机。高清横版为 1280×720、30 fps、12 秒，竖版为 720×1280、60 fps、9 秒。长航线测试采用 640×360 预演画质，实际完成 3600 帧母片、7200 帧插帧和 4320 帧变速短版。不同电脑可能有色彩和噪点差异。未对所有操作系统、Blender 版本或聊天 AI 进行实测。
