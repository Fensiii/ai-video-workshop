#!/bin/sh
# 给宣传片配声音：音乐 + 游戏声效混在一起，画面原样不动
# 用法：sh mix.sh 原片.mp4 宣传曲.wav 游戏声效.wav 输出.mp4
# 原片、宣传曲、游戏声效都在 cycrabs-games 的 media 分支（宣传曲/ 里有说明）
set -e
ffmpeg -v error -y -i "$1" -i "$2" -i "$3" -filter_complex \
  "[2:a]volume=0.47[fx];[1:a][fx]amix=inputs=2:normalize=0,volume=-2.9dB[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 160k -shortest -movflags +faststart "$4"
