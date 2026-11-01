# 成品视频库

每一支做完交付的最终视频都存在这里，一个作品一个目录：`works/<日期>_<英文短名>/`。
目录里放成片 `.mp4`、缩略拼图 `thumbs.jpg`（全片均匀 12 帧），以及字幕、生成脚本等配套文件。

| 目录 | 成片 | 时长 | 规格 | 说明 |
|---|---|---|---|---|
| `2026-10-17_bitcoin-2010-2026/` | `bitcoin_2010-2026_16x9.mp4` | 3:14 | 1920×1080 30fps | 比特币 2010–2026 走势，一比一复刻 `references/data-history/nasdaq-55y.mp4`；只有合成音效；含镜头晃动、推近和图上标注。生成脚本在 `src/`，经验见 skill `data-history-video` |
| `2026-11-01_xrp-2014-2026-en/` | `xrp_2014-2026_en_16x9.mp4` | 2:02 | 1920×1080 30fps | **英文 YouTube 版** XRP 单独一支：英文卡片/字体（Cinzel、Playfair Display、Inter）、绿涨红跌、史诗管弦配乐（FluidR3 采样，CC BY）、−14 LUFS；附 `youtube_thumbnail.jpg`（1280×720）、`youtube.md`（标题/简介/章节/标签/署名）、纯配乐 `xrp_epic_score.m4a`。脚本在 `src/` |
| `2026-11-01_dogecoin-2014-2026-en/` | `dogecoin_2014-2026_en_16x9.mp4` | 2:02 | 1920×1080 30fps | **英文 YouTube 版** 狗狗币单独一支，规格同上；附缩略图、`youtube.md`、纯配乐 `dogecoin_epic_score.m4a`。脚本在 `src/`（与 XRP 版相同，`ASSET=doge`） |
| `2026-10-31_xrp-doge-2014-2026/` | `xrp_doge_2014-2026_16x9.mp4` | 3:26 | 1920×1080 30fps | XRP（瑞波币）+ 狗狗币 2014–2026 两幕走势，沿用比特币版的透视图表、镜头晃动、推近和图上标注；配采样合成的史诗管弦配乐（120 BPM，重音对齐事件）+ 轻音效，配乐单独存为 `xrp_doge_epic_score.m4a`。生成脚本在 `src/` |
| `2026-10-17_song-mv-duanfa/` | `duanfa-girl-mv_16x9.mp4` | 1:10 | 1920×1080 | 《幻昼》×《短发女孩》×《take me hand》混剪，带歌词字幕；`lyrics.ass` / `lyrics.lrc` 为歌词时间轴 |

## 不在库里的旧作品

特斯拉三个项目（2D 进化动画、进化史科普配音版、“特斯拉，凭什么？”无配音版）当时只提交了代码，
没有提交成片。代码在分支 `tesla-evolution-video`、`tesla-evolution-explainer`，需要成片时按各自 README 重新渲染后补进这里。

## 存放规则

- 每次交付最终视频时同步存入，并在上表加一行；改版就覆盖同一目录里的成片并更新说明。
- 单文件不能超过 100MB（GitHub 上限），超了用两遍编码压到约 90MB 以内。
