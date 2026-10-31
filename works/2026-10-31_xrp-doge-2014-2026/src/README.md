# XRP + 狗狗币 2014–2026：生成脚本

成片：`../xrp_doge_2014-2026_16x9.mp4`（3:26，1920×1080 30fps，AAC 192k，−16 LUFS）。
画面引擎沿用比特币版（`works/2026-10-17_bitcoin-2010-2026/src/`），改成按资产分幕；配乐是用采样合成的史诗管弦乐。

## 结构（全局时间轴，120 BPM，一小节 = 2 秒）

| 段 | 全局秒 | 内容 | 渲染 |
|---|---|---|---|
| opening | 0–6 | 片头“瑞波币 × 狗狗币”，两条历史曲线赛跑 | `bookends.py` |
| xrp | 6–100 | 第一幕：章节卡 → 走势（2014.08–2026.05）→ 全景总结“约 240 倍” | `render.py`（ASSET=xrp） |
| doge | 100–194 | 第二幕：同上，“约 67 倍” | `render.py`（ASSET=doge） |
| finale | 194–206 | 两币同起点（首日=1×）对比 + 结束语 + 数据来源 | `bookends.py` |

## 文件

- `assets.py`：**所有文案和事件都在这里**（事件时刻、日期、类别、标题、数值、说明、标签、章节、里程碑、总结语）。
  事件时刻都是整数秒，大事件放偶数秒（小节头），配乐重音自动对齐。
- `common.py`：按 `ASSET` 环境变量加载一个资产；时间映射（事件 + 里程碑做锚点）、镜头预计算、`dump_timeline()`。
- `render.py`：单幕逐帧渲染（skia）。`bookends.py`：片头片尾。
- `render_chunk.py` / `run_render.py`：每个分块开独立进程渲染（模块级全局状态按资产区分），4 路并行后 concat。
- `music.py`：配乐（MusyngKite 采样：弦乐、铜管、合唱、太鼓、定音鼓、钢片琴、拨弦…），XRP 段 D 小调、狗狗币段 E 小调、结尾回 D 大调。
  能量曲线按行情手写关键帧；暴跌 = braam（低音铜管）+ 前一拍留空，顶点 = 全奏 + 合唱，里程碑 = 钟琴闪光。
- `sfx.py`：轻音效（推镜呼啸、锁定滴答、测量划过、闪光），无音高元素，不和配乐打架。
- `mix.py`：压缩 + 低频/高频搁架 + 前瞻限幅，迭代到 −16 LUFS、真峰值 ≤ −1.6 dBTP。
- `sheet.py`（静帧拼图）、`loudcurve.py`（每小节响度）用于自检；`egl_stub.c` 见下。

## 复现

```bash
bash setup.sh                                   # 数据、字体、采样、libEGL 假库
export LD_LIBRARY_PATH=$(pwd)/../lib
ASSET=xrp python3 render.py 40.3 92.5           # 单帧 -> ../work/test_xrp/
python3 bookends.py o:2.6 f:9.0                 # 片头/片尾单帧
python3 run_render.py xrp 34 44                 # 小样
python3 run_render.py                           # 全片无声 -> ../out/video_noaudio.mp4（4 核约 12 分钟）
for a in xrp doge; do ASSET=$a python3 -c "import common; common.dump_timeline('../work/timeline_$a.json')"; done
python3 music.py && python3 sfx.py && python3 mix.py   # -> ../out/mix.wav
cd ../out
ffmpeg -y -i video_noaudio.mp4 -c:v libx264 -preset slow -b:v 3300k -pass 1 -an -f null /dev/null
ffmpeg -y -i video_noaudio.mp4 -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset slow -b:v 3300k -pass 2 \
  -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart xrp_doge_2014-2026_16x9.mp4
```

## 备注

- 数据：Coin Metrics 社区 CSV 日收盘价，截至 2026-05-23（`assets.DATA_END` 固定截止日，数据更新后重跑结果不变）。
- Coin Metrics 的 XRP `CapMrktCurUSD` 按约 1000 亿总量计算，偏大，视频里没有用它写 XRP 市值；狗狗币的市值可用。
- skia-python 144 链接了 3 个 EGL 符号，Chromium 自带的 libEGL.so 已不导出它们，所以用 `egl_stub.c` 编一个假库（只做 CPU 光栅化）。
