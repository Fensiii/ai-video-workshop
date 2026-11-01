---
name: video-project-playbook
description: 本仓库历次视频项目的经验总结与可复用代码索引（特斯拉进化 2D 动画、特斯拉进化科普配音版、特斯拉凭什么无配音版、歌曲混剪 MV 加歌词、比特币历史走势复刻）。用户要做新视频、复刻参考视频、做科普/解说/动画/歌词 MV、问“上次怎么做的”时先读这里，再决定复用哪套代码。
---

# 视频项目经验手册（ai-video-workshop）

各项目代码在不同分支，`main` 上没有。用 `git fetch origin <分支>` 后
`git show origin/<分支>:<路径>` 读，或 `git checkout origin/<分支> -- <目录>` 取回。

| 项目 | 分支 / 目录 | 形式 | 技术栈 |
|---|---|---|---|
| 特斯拉车型进化（2D 动画） | `tesla-evolution-video` / `tesla-evolution/` | 60s、1080p60、无声，车辆拆解变形换代 + 实拍起飞 | skia-python 逐帧 |
| 特斯拉车型进化史（科普） | `tesla-evolution-explainer` / `tesla-evolution/` | 4分20秒、中文配音 + 字幕 | HTML 动画 + Playwright 截帧 + 离线 TTS |
| 特斯拉，凭什么？（无配音） | `tesla-evolution-explainer` / `tesla-success/` | 2分38秒、字幕 + 合成配乐 | Canvas/DOM + Playwright + numpy 配乐 |
| 歌曲混剪 MV | `works/2026-10-17_song-mv-duanfa/`（原分支 `claude/song-music-video`） | 16:9 混剪 + 卡拉 OK 式歌词 | ffmpeg + ASS/LRC 字幕 |
| 比特币 2010–2026 | `works/2026-10-17_bitcoin-2010-2026/`（成片 + `src/`） | 3分14秒复刻、只要音效 | skia-python + numpy 音效 |
| XRP + 狗狗币 2014–2026 | `works/2026-10-31_xrp-doge-2014-2026/`（成片 + `src/`） | 3分26秒、两幕 + 史诗配乐 | skia-python + 管弦采样作曲（MusyngKite） |
| XRP / 狗狗币 英文 YouTube 版 | `works/2026-11-01_xrp-2014-2026-en/`、`works/2026-11-01_dogecoin-2014-2026-en/` | 各 2分02秒、英文、单独成片 | 同上 + FluidR3 采样 + YouTube 缩略图/文案 |
| 视频 skills 库 | `claude/add-video-toolkit-skills` / `.claude/` | 130 个 skills（Remotion、HyperFrames、配音、自媒体等） | 见该分支 `CLAUDE.md` |

比特币这类“资产历史走势复刻”有单独的详细 skill：`data-history-video`。

**参考素材库 `references/`**：用户给过的参考视频按类型归档（数据走势、歌词 MV、暗金科普、卡通科普、哲思极简），
每个配缩略拼图，`references/README.md` 写了各风格要点。接新需求先看这里有没有同类参考。

---

## 一、通用流程（每次都照做）

1. **先吃透需求和参考**：用户给参考视频就逐帧拆（1fps 拼图 + 关键帧全分辨率 + 取色），
   不凭印象。“一比一”指版式、配色、节奏、特效都照抄，只换内容。
2. **确认形式**：比例（默认 16:9 1920×1080）、帧率（动画 30/60）、时长、
   要不要配音/音乐/音效。用户说“只要音效不要配音”时：不配人声、不用音乐素材，音效全部程序合成。
3. **写数据/分镜文件，和渲染代码分开**：`script.json`、`story.json`、`cars.py`、`EVENTS_RAW`。
   改文案只动数据文件。
4. **先出静帧预览**（每套代码都有 `--preview`、`--still` 或 `render.py t1 t2`），
   拼成拼图检查版面、重叠、出界，再全片渲染。
5. **并行分段渲染**：4 路分段 → 各自编码 → `ffmpeg concat -c copy` 拼接 → 最后混音。
6. **成片自检**：ffprobe 看规格；抽 8 帧拼图看画面；ebur128 看响度（约 −16 LUFS、真峰值 ≤ −1 dB）。
7. **存参考**：用户上传的参考素材会随容器消失——当场存进 `references/<类型>/`，
   配缩略拼图并更新 `references/README.md`。
8. **存成片**：最终视频同步存进 `works/<日期>_<英文短名>/`（成片 + thumbs.jpg + 字幕/脚本），更新 `works/README.md`。
9. **交付**：`SendUserFile` 发视频；说明数据截止日、改编点、需要用户复核的文案。
   提交到新分支，不直接推 `main`，不擅自开 PR。

## 二、环境与工具坑（云端容器）

- 网络白名单很窄：`raw.githubusercontent.com`、`registry.npmjs.org`、`pypi.org` 能用；
  多数行情 API、Google Fonts、CDN 被 403。先 `curl -I` 探测，失败就换 npm/GitHub 源。
- **字体**：系统只有文泉驿。好看的中文字体走 npm：
  `@expo-google-fonts/noto-serif-sc`、`noto-sans-sc`、`inter`（内含 TTF，可直接给 skia/PIL 用）；
  网页项目用 `@fontsource/noto-serif-sc`，渲染前 `await document.fonts.ready`。
- **skia-python** 缺 `libEGL.so.1`：把 `/opt/pw-browsers/chromium-*/chrome-linux/libEGL.so`
  软链成 `libEGL.so.1`，目录加进 `LD_LIBRARY_PATH`。
- **Playwright**：Chromium 已预装，不要 `playwright install`；
  `NODE_PATH=$(npm root -g) node render.js`，必要时 `CHROMIUM_PATH=/opt/pw-browsers/chromium`。
- 多进程渲染用 fork；随机数种子别用 Python `hash()`（每进程不同），用 `zlib.crc32` 或固定种子。
- GitHub 单文件上限 100MB：加镜头晃动等高细节画面后 crf19 会超；用两遍编码 `-b:v 3500k`
  （约 3 分钟 ≈ 90MB）。
- 长任务（全片渲染 10+ 分钟）放后台，用 `until grep ... ; do sleep 10; done` 等完成，不要轮询刷屏。

## 三、三种渲染路线怎么选

| 路线 | 适合 | 代表项目 | 要点 |
|---|---|---|---|
| **skia-python 逐帧** | 发光曲线、粒子、透视图表、矢量变形，追求电影感 | 比特币、特斯拉 2D 动画 | 0.3–0.7 s/帧；numpy 半分辨率算光效再 kPlus 叠加 |
| **HTML/Canvas + Playwright 截帧** | 字幕多、版式多、DOM 排版方便的科普/解说 | 两个特斯拉科普 | 页面暴露 `window.renderAt(t)`，纯函数按时间绘制；截 JPEG 管道给 ffmpeg |
| **ffmpeg 剪辑 + ASS 字幕** | 已有素材的混剪、MV、加歌词 | 歌曲混剪 | ASS 控字体/描边/淡入淡出，另出 LRC 方便复用 |
| Remotion / HyperFrames | 用户点名或需要 React 组件化 | skills 库 | 读 `claude/add-video-toolkit-skills` 分支的 `CLAUDE.md` 路由 |

`renderAt(t)` 必须是**无状态**的（同一 t 永远画出同一帧），这样才能任意分段并行、随时预览。

## 四、各项目的具体经验

### 1. 特斯拉车型进化 2D 动画（skia）
- 车型精度：照参考侧面图**描摹轮廓点**，再按官方长、高、轴距、前后悬**分段映射**，比例 1:1；
  官方没公布的车按公开图推算，并在 README 写明。
- 描摹校准工具 `trace.py`：把参考图放大叠网格、轮廓、轮心，逐车对照修点。
- 轮廓用 Catmull-Rom 平滑，角点标 sharp；所有可变形部件重采样到固定点数（96/320）才能插值变形。
- 换代转场：旧车拆成零件 → 空中变形 → 组装成新车；车头朝右、锁定画面中央，背景视差滚动。
- 实拍拼接 `footage.sh`：`delogo` 去台标 → 分段线性 `crop` 跟踪车身 → `hflip` 统一车头方向 →
  `setpts=3*PTS` 慢放 + `minterpolate` 补帧到 60fps → 锐化调色。
- 封面单独脚本 `cover.py`，标题定稿“会飞的车”；封面要有主体动势（倾斜起飞 + 历代残影 + 辉光）。

### 2. 特斯拉进化史科普（配音版）
- `script.json` 每行 `[字幕, 朗读文本]`：**朗读文本把数字、年份写成汉字**，人名间隔号改逗号，
  防止 TTS 读错。
- 离线 TTS：sherpa-onnx + `vits-melo-tts-zh_en`，speed 0.88；逐句合成并记录每句起止时间，
  生成 `timeline.json`，画面和字幕都按它对齐（**画面跟配音走，不是配音跟画面走**）。
- 句间 0.35s、场景间 0.9s、片头 1.2s、片尾 2.5s 留白。
- 混音 `loudnorm=I=-16:TP=-1.5:LRA=11`。

### 3. 特斯拉，凭什么？（无配音版）
- 结构：开场直接上高潮（市值破万亿）→ 回到 2008 生死关头 → 五个原因分章 → 数据 → 结尾。
- 字幕标记：`【】` 渲染成金色、`〔〕` 渲染成红色，关键词一眼可见。
- 配乐用 numpy 合成（和弦 pad、琶音、贝斯、底鼓，100BPM），
  `story.json` 里的 `hits` 是重音时刻，音乐强度曲线按分镜手工给点，**重音和画面切换对齐**。
- 标签/字块防重叠要单独处理（有一次专门修“标签压到合并块”）。

### 4. 歌曲混剪 MV
- 多首歌混剪（《幻昼》×《短发女孩》×《take me hand》），16:9 输出。
- 歌词做成 ASS：歌词样式 78 号白字深色描边、底部居中；片头歌名样式左上角；
  每句 `\fad(120,120)`，片头 `\fad(400,400)`；同时导出 LRC。
- 歌词时间轴要逐句对准演唱；混剪接点放在乐句边界。

### 5. 比特币历史走势复刻
详见 `data-history-video`。要点：数据从 Coin Metrics GitHub CSV 取（有半年延迟）；
到事件时减速；暴跌/黑天鹅镜头冲击晃动（7–16Hz），震荡行情手持晃动；
重要节点推近放大 + 锁定框、价格日期标签、ATH 虚线、涨跌测量箭头；音效全合成。

### 6. XRP + 狗狗币（双资产两幕 + 史诗配乐）
- 结构：片头双标题（两条历史曲线赛跑）→ 第一幕 XRP → 第二幕狗狗币 → 片尾“同起点 1×”对比 + 结束语。
  每幕都有章节卡、预览曲线、“一切，从 X 美元开始”、走势、全景总结（倍数 + 一句话）。
- 引擎按 `ASSET` 环境变量切资产；**每个渲染分块开独立进程**（模块级全局状态不能在同进程切换）。
  分段衔接：背景漂移用全局时间 `tg = GT0 + t`，幕尾 0.8 秒溶回“裸背景”，下一段首帧就是同一张背景，硬切也看不出。
- **事件时刻全取整数秒，大事件放偶数秒**：120 BPM 下正好落在拍点/小节头，配乐重音天然对齐画面。
- 史诗配乐（用户说“配 epic music”时）：`raw.githubusercontent.com/gleitz/midi-js-soundfonts`（MusyngKite，每音一个 mp3）可下载，
  弦乐/铜管/合唱/太鼓/定音鼓/钢片琴/拨弦都有。先测各乐器起音：contrabass、violin、brass_section、tuba 起音快，适合跑动和重音；
  cello、french_horn、string_ensemble 起音慢，只做长音。能量曲线按行情手写关键帧（牛市全奏 + 合唱 + 主题旋律，熊市小调 + 震音弦乐），
  暴跌用 braam（低音铜管簇）且前一拍留空，顶点用全奏 + 合唱 + 镲；音效只留无音高的（呼啸、滴答、闪光），别和配乐撞调。
- 听不到声音时的客观自检：色度分析（每半小节计划和弦音的能量占比，均值约 0.74 正常）、起音检测（事件点 onset 偏差中位数 0 ms）、
  每小节最大瞬时响度曲线（`loudcurve.py`）、频谱图。频谱里的恒定细线先按和弦核对，别误判成卡音。
- 山寨币价格跨 4 个数量级：价格按有效数字显示，网格刻度用 `np.format_float_positional` 避免科学计数；
  曲线下跌期会顶进左上角 HUD，给年份/价格加深色径向衬底。Coin Metrics 的 XRP 市值按总量算（偏大），不要引用。
- skia-python 144 起 Chromium 的 libEGL.so 不再导出它要的 3 个符号：用 `egl_stub.c` 编一个假 libEGL.so.1（CPU 光栅化用不到）。

### 7. 英文 YouTube 版（XRP、狗狗币各一支）
- 用户要“发 YouTube、改英文、分开做”：每个资产一支独立视频（片头标题卡 → 走势 → 全景总结 → 数据来源 → 淡出黑场），
  不再要双资产片头片尾。英文比中文占字多，节奏放慢到每事件约 4 秒（2 分钟一支）。
- **配色按西方习惯改成绿涨红跌**（中文版是红涨绿跌）：光柱、曲线、事件类别、HUD 数值、背景情绪色都要一起翻。
- 英文字体：Cinzel（大标题、章节名、总结倍数，数字是等高的）、Playfair Display（卡片标题、金句；它的数字是旧式数字、
  也没有 ▲▼，不要用来排倍数和箭头）、Inter（数字和 UI，▲▼≈×→ 都有）。卡片标题和说明行用 `fit_font()` 自动缩字。
- 日期写 “Dec 22, 2020”，类别写 CRASH / LAWSUIT / PEAK 等（`CAT_EN`）；年月显示 “DEC 23”。
- 母带按 YouTube：−14 LUFS、真峰值 ≤ −1 dBTP；限幅阈值要比目标真峰值再低约 1 dB（样点峰值和真峰值差 0.5–1 dB）。
- 授权：MusyngKite 采样是 CC BY-SA 3.0，FluidR3_GM 是 CC BY 3.0 → 上传用 FluidR3 并在简介里署名；
  Coin Metrics 社区数据是 CC BY-NC 4.0（非商业），频道若开通收益要提醒用户。FluidR3 的 violin 起音慢（约 260 ms），
  快速跑动改用 synth_strings_1 + 拨弦叠加。
- 交付 YouTube 包：`thumbnail.py` 出 1280×720 缩略图（大字标题 + 价格区间 + 倍数胶囊，背景是去掉 HUD 的走势图）；
  `youtube.md` 写标题候选、简介、章节、标签、署名。章节第一个必须是 0:00、至少 3 段、每段 ≥ 10 秒，太短的时代要合并。
- skia 小坑：`skia.Surface(numpy数组)` 时数组要一直保持引用，否则写入已释放内存会段错误；`canvas.scale()` 不接受锚点参数。

## 五、用户偏好（已确认过的）

- 回复用中文；视频默认 16:9 1080p。
- “一比一复刻”要求极高：版式、配色、节奏、特效逐项对齐原片。
- 重大波动必须有镜头晃动；关键信息必须推近放大并在画面上标点（锁定框、数值、箭头）。
- 要求“只要音效不要配音”时，不加人声、不加音乐。
- 要求“配 epic music”时：可以用采样合成管弦配乐，重音对齐画面事件；保留少量无音高 UI 音效；配乐另存一份音频文件。
- 发 YouTube 的英文版：16:9、每个币单独一支、全英文、绿涨红跌、−14 LUFS，附缩略图和上传文案。
- 数字要和真实数据一致；不确定的事实不编，写得保守并告知。
- 每次做完要提交推送；文件别超 GitHub 100MB。

## 六、新项目起手清单

1. 判断类型 → 选上表的渲染路线和最接近的旧项目，取回它的代码当模板。
2. 拆参考 / 写分镜数据文件。
3. 准备字体、数据、素材（注意网络白名单）。
4. 出 6–10 张关键静帧拼图确认 → 出 5–10 秒小样看动态 → 全片并行渲染。
5. 合成音频（配音 / 配乐 / 音效），响度统一后混入。
6. 自检、交付、提交到新分支；把新经验补进本文件。
