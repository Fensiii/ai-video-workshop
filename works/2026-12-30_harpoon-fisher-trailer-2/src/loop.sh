# bash loop.sh 场景-尺寸 ：143 帧循环，最后 10 帧淡回开头；静图取成片第一帧
cd "$(dirname "$0")"; W=/home/user/cycrabs-website/public; k=$1; s=${k##*-}; crf=25; [ $s = m ] && crf=26; n=$(ls cl/$k/*.jpg | wc -l); [ $n = 153 ] || { echo "$k 帧数 $n"; exit 1; }
# 正片 = 第 10..152 帧；其中最后 10 帧跟第 0..9 帧叠化，接回第 10 帧
ffmpeg -v error -y -framerate 30 -i cl/$k/%04d.jpg -filter_complex "[0]split[a][b];[a]trim=start_frame=10:end_frame=153,setpts=PTS-STARTPTS[a];[b]trim=start_frame=0:end_frame=10,setpts=PTS-STARTPTS+133/30/TB,format=yuva420p,fade=in:st=4.4333:d=0.3333:alpha=1[b];[a][b]overlay=eof_action=pass,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -frames:v 143 -an -c:v libx264 -preset slow -crf $crf -maxrate 3500k -bufsize 5M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart $W/video/v3-$k.mp4
ffmpeg -v error -y -i $W/video/v3-$k.mp4 -frames:v 1 st/$k.png; ffmpeg -v error -y -i st/$k.png -quality 84 -compression_level 6 $W/img/v3-$k.webp
ls -la $W/video/v3-$k.mp4 $W/img/v3-$k.webp | awk '{printf "%s %s  ",$5,$9} END{print ""}'
