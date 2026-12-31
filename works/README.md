# 成品视频库

每一支做完交付的最终视频都存在这里，一个作品一个目录：`works/<日期>_<英文短名>/`。
目录里放成片 `.mp4`、缩略拼图 `thumbs.jpg`（全片均匀 12 帧），以及字幕、生成脚本等配套文件。

| 目录 | 成片 | 时长 | 规格 | 说明 |
|---|---|---|---|---|
| `2026-10-17_bitcoin-2010-2026/` | `bitcoin_2010-2026_16x9.mp4` | 3:14 | 1920×1080 30fps | 比特币 2010–2026 走势，一比一复刻 `references/data-history/nasdaq-55y.mp4`；只有合成音效；含镜头晃动、推近和图上标注。生成脚本在 `src/`，经验见 skill `data-history-video` |
| `2026-10-17_song-mv-duanfa/` | `duanfa-girl-mv_16x9.mp4` | 1:10 | 1920×1080 | 《幻昼》×《短发女孩》×《take me hand》混剪，带歌词字幕；`lyrics.ass` / `lyrics.lrc` 为歌词时间轴 |
| `2026-12-26_harpoon-fisher-trailer/` | `harpoon-fisher-trailer-{en,de,zh}.mp4` | 0:37 | 1920×1080 60fps | 《鱼叉渔夫》游戏预告片，英/德/中三版；画面全部由 Playwright 按虚拟时钟逐帧拍真实游戏，音效取自游戏，配乐是游戏自带的“小岛”曲；字幕已烧录并附 SRT。已放在 cycrabs.com 的游戏页。生成脚本在 `src/`（文案改 `story.js`，镜头改 `scenes.js`；依赖 `cycrabs-games` 和 `cycrabs-website` 两个仓库的本地副本） |
| `2026-12-30_harpoon-fisher-trailer-2/` | `harpoon-fisher-trailer-2.mp4`（1080p）、`…-phone.mp4`（720p） | 0:51 | 1920×1080 60fps | 《鱼叉渔夫》4.9 宣传片，画面由游戏会话录制（中文界面，源文件在 cycrabs-games 的 `media` 分支，原片没有声音），这里配上专门写的宣传曲（游戏会话用 LMMS 作曲，乐器采样来自 CC0 的 VSCO 2 CE）加游戏声效。官网三种语言共用。`src/` 是混音脚本 `mix.sh`，以及官网 7 个循环场景的逐帧拍摄脚本（`rig.js` + `plays/`，拍完用 `loop.sh` 拼循环） |

## 不在库里的旧作品

特斯拉三个项目（2D 进化动画、进化史科普配音版、“特斯拉，凭什么？”无配音版）当时只提交了代码，
没有提交成片。代码在分支 `tesla-evolution-video`、`tesla-evolution-explainer`，需要成片时按各自 README 重新渲染后补进这里。

## 存放规则

- 每次交付最终视频时同步存入，并在上表加一行；改版就覆盖同一目录里的成片并更新说明。
- 单文件不能超过 100MB（GitHub 上限），超了用两遍编码压到约 90MB 以内。
