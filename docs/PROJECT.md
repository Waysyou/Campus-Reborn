# 从模板到你的校园

当一栋楼的方向看错了，树影、玻璃和渲染精度都救不了它。先用一张平面图和三对固定机位判断空间，再为每处地标定近景。

## 1　先拿到可以复查的证据

运行 `python campus.py init work/mine`。它新建独立目录，不会覆盖已有项目。把照片和视频放在 `references/`，在 `BRIEF.md` 说明目标和暂停点，按 `evidence.csv` 登记观察结果。丢失拍摄方向的参考图用 A、B 机位代称。

| 证据示例 | 能得出的结论 | 下一步能做什么 |
| --- | --- | --- |
| 总览图 A，门口有方向箭头 | 主楼位于门内正前方，运动区在右后 | 画出楼体范围，先不假定精确米数 |
| 进门走拍 00:06，左侧门墙开始出框 | 横屏门墙位于画面左三分之一，右侧有门岗 | 设置入门关注点，另找一张正面照片核对文字 |
| 正面照 B，四层、每层 13 个重复窗组 | 四层有依据，窗组可暂按 13 个开间建 | 侧面进深仍待确认，不用正面窗宽猜出具体米数 |
| 用户说操场后面是小坡 | 去掉错误的道路 | 先在工程副本补一小片有坡度的地形，回到高机位检查 |

如果有总览图的像素坐标，先把门中心记为 G，将入校方向单位向量记为 F。图像的 y 向下，右向量 R 取 (−Fy, Fx)。地标像素 P 可先换算为 x=(P−G)·R×s、y=(P−G)·F×s。s 是每像素对应的米数，没有已知长度就记作估算。斜拍画面的远近有透视差，只用它判断位置和遮挡，不能当成等比例平面。换算示例见下一段。

**例子**　图上校门在 (500,900)，正前方是 (500,800)，取 F=(0,−1)、R=(1,0)。若一段估计 10 米的道路宽 100 像素，s≈0.1。左侧楼中心 (180,550) 就约为 (−32,35)。保存这条计算的来源，换到更好的总览后再修正。

## 2　改配置和出图

[短镜头配置](../examples/courtyard.json) 和 [完整航线配置](../examples/long-flight.json) 都使用 schema 1。保留字段名，换掉示例值。JSON 使用 UTF-8，双引号，没有注释或行末多余逗号。`python campus.py check --project work/mine/project.json` 是字段和路线检查入口，具体校验在 [plan.py](../engine/plan.py)。

| 字段 | 单位和改法 |
| --- | --- |
| title、sign、seed | 场景名可中文。门牌使用 Blender 内置字体，最多 24 个可打印 ASCII 字符，可留空。中文校名在 Blender 副本中另设有权使用的字体并打包。seed 固定树冠和窗户的随机变化 |
| fps、seconds | 整数帧率，秒数乘帧率必须是整数。改时长还要修改 reveal、flight 和 phone。镜头的最后一行时间等于 seconds |
| reveal | 白模上色开始与结束的原片秒数，例如 [0.6,2.85]。上色从校门附近向外展开 |
| sun | altitude 为太阳高度角，azimuth 从校内 +Y 朝右顺时针量，size 为角直径，单位度。energy 是灯光能量。拍照时看树影方向再改它们 |
| gate | clear_width 是门柱内净距，height 为柱高，avenue_end 为门内主路到达的 y。单位均为米，门中心固定 (0,0) |
| buildings | 每行一个对象。id 唯一，center 是 [x,y]，bays 为开间数，floors 为层数，depth 为进深。yaw 绕 Z 轴逆时针为正，0 时正面朝 −Y |
| style | clock 有钟塔和雨棚，至少 5 开间、2 层。gallery 带外廊，brick 是砖色墙体。生成器用 3.5 米开间和 3.6 米层高。正式楼体不符合时可修改 architecture.py 或直接细化工程 |
| trees | 每行 [首棵x, 首棵y, 每次增加x, 每次增加y, 棵数, 参考高度]。例如 [−8,4,0,5,4,6] 表示从 (−8,4) 往里每隔 5 米一棵，共 4 棵。无树填 [] |
| landmark、court、track | 各自的 [x,y] 中心。地标带广场，球场和跑道可以用 null 关闭。跑道为近似模型，实际轮廓请改 garden.py |
| walks | 每行 [起点x,起点y,终点x,终点y,宽度]。道路与建筑独立，移动楼体后同步改路。可留 [] |
| flight | 每一行 [秒数,[相机x,y,z],[目标x,y,z],侧倾角,焦距毫米]，从 0 严格递增。相机与注视点分开，转弯时视线提前。侧倾建议先从 0～4 度试起 |
| phone | 每行 [原片秒数,关注点横向比例]。0 是左边，0.5 是正中，1 是右边。时长覆盖原片，变速后自动按来源时间取值 |

试着做一次有明确结果的替换。将 `work/mine/project.json` 的主楼 floors 从 4 改成 5，西廊 yaw 改成 5，sign 改为 GROVE，gate.clear_width 改成 11.7。保留门的位置。随后逐条运行下面的命令。

```text
python campus.py map --project work/mine/project.json --file work/mine/layout-01.svg
python campus.py proof --project work/mine/project.json --out work/review-01
python campus.py check --project work/mine/project.json
```

用浏览器打开 SVG，比对 [教学示例](../media/courtyard.svg)。查看 `work/review-01/proof/` 中的 01_top、02_gate、03_return 三对白模和彩色图。主楼应多出一排窗，西廊稍旋转，门变宽，校名墙可读。固定机位与飞行相机分开，布局阶段允许航线还未改好。每轮使用新图名和新输出目录，保留两轮对照。

## 3　进 Blender 精修

```text
python campus.py build --project work/mine/project.json --out work/model-01
```

打开 `work/model-01/scene.blend`。场景按道路、校门、楼栋、地标、植被、运动区组织。按空格看轨迹，小键盘 0 切换相机，F12 检查当前帧。实体视图只适合看位置和轮廓，白模过渡和反射以渲染为准。按集合或网格分件编辑，共享网格的实例要独立修改时先设为单用户数据。

- **近景**　按实拍更换地标。先对齐地标底部与人物眼高，再调局部比例。门框有厚度，玻璃与框错开位置，斜角看时可读出窗台和雨棚进深。用自己的标识，缺少文字证据时留空。
- **中景**　把叶片透光、枝干粗细、树冠稀疏处和修剪高度作为树种特征。按实际树列分布，适量变化，不让一排近景树都像同一棵。资产先核对使用范围、面数和纹理路径。
- **远景**　完成轮廓、墙外地形、树带和楼顶设施。返工时先用回望机位看遗漏。街道、围墙和跑道的相对方向比远处一扇窗更影响辨识度。
- **白模过渡**　新增材质需要接入同样的混合节点。参照 [daylight.py](../engine/daylight.py) 的几何位置、距离、映射范围和 Mix Shader，或另存两套场景分层渲染。直接导入的第三方材质不会自动变白。树叶有透明贴图时保留 alpha，避免白模阶段出现方形卡片。

把精修结果另存到 `work/mine/final.blend`。生成器不会读取手工改动。确定后续使用 JSON 还是手工工程，写进交接记录。修改外部图片或模拟缓存后必须换新目录，不能只看同名文件。

## 4　检查航线和续渲

`check` 每帧计算三次 Hermite 轨迹，检查地面、楼体近似包围盒、门口和地标。发生碰撞时找到报错秒数前后的两行，同时修改相机与注视点。树叶、路灯、栏杆、镜头近裁剪和外部模型需要看画面。`gate_frame` 为空时回看路线是否飞过校门上方。镜头键以原片秒数为准，帧号从 1 开始。

```text
python campus.py render --project work/mine/project.json --out work/v01 --frames 1,147,214,360
python campus.py render --project work/mine/project.json --out work/v01 --score
```

第二行用整条轨迹填满其余帧。默认 `render` 没有音轨，`--score` 使用循环练习音乐，`--music work/mine/song.wav` 可用本地配乐，短音轨末尾补静音，长音轨在片尾淡出。`demo` 则默认有配乐。`--frames` 只渲 PNG，不需要 FFmpeg。改变时长后要重新选择测试帧。

**使用自己已打包的 .blend**，以下命令适用于时间轴至少 3 帧、仅一台活动相机的副本。帧号是相对起始帧的编号，第 1 个输出对应工程的 frame_start。平时请挑三个分散的代表帧。

```text
python campus.py render --blend work/mine/final.blend --quality hd --frames 1,2,3 --out work/own-hd
python campus.py render --blend work/mine/final.blend --quality hd --out work/own-hd --score
```

只处理可信源文件。先本地化链接库、打包图片和字体，使用整数帧率、倍率 1，并检查场景相机和时间轴。工具从磁盘读取，在内存中改用 Cycles、方形像素、16:9 尺寸和不透明 RGB PNG，关闭合成、序列编辑器及多视图，禁用自动脚本执行。复杂合成、依赖脚本或模拟的项目建议直接从原生 Blender 输出母片再进 [后期](POST.md)。脚本不会修改传入的 .blend，也不会给任意外部场景重设白模、灯光或飞行路线。

| 画质 | 尺寸 | 采样 | 推荐用途 |
| --- | --- | --- | --- |
| tiny | 320×180 | 2 | 快速试跑 |
| preview | 640×360 | 4 | 预演全路线，默认值 |
| hd | 1280×720 | 16 | 细节复查 |
| master | 1920×1080 | 48 | 经用户同意的正式出片 |

`--device auto` 优先探测可用的 Cycles GPU 后端，读 `settings.json` 确认选中了什么。没有合适 GPU 时用 CPU。驱动或显存异常时换输出目录，加 `--device cpu` 小规模测试。设备选择记录不等同于测量 GPU 利用率。

续渲时重跑原命令。工具按清单匹配配置、代码、设备与 Blender 版本，检查 PNG 尺寸、数据块与 CRC，跳过正常帧。坏帧另存为 `.bad-时间戳.png` 后再补齐。不要并发写同一目录。`last_run.json` 是最近一次完成的记录，异常中断以帧文件为准。不要把清单复制到另一个项目来绕过不匹配。估时可用预热后代表帧的秒数中位数乘剩余帧数，磁盘可用样本平均大小乘总帧数再加视频、分段和安全余量。
