#!/bin/bash
# Rakit video Voting Usulan Negara Merdu — capture ALIENWARE (GPU), resep UT/Ep8.
# Resample nearest-timestamp ke 24fps (duplikasi murni). TANPA minterpolate,
# TANPA setpts, TANPA atempo (semua VO muat di bloknya).
# VO lokal terukur: seg1 4,51 | seg2 4,50 | seg3 5,12 | seg4 5,93 | seg5 10,63.
# Blok: s1 6,2 | s2 6,0 | s3 6,6 | s4 7,4 | s5 12,4 = 38,6 dtk.
set -e
cd ~/workspace/pinarak/konten/voting-usulan
F=frames_vtr
O=overlay
V=voicestudio
mkdir -p rakit
cp $V/seg1.wav rakit/vo1.wav
cp $V/seg2.wav rakit/vo2.wav
cp $V/seg3.wav rakit/vo3.wav
cp $V/seg4.wav rakit/vo4.wav
cp $V/seg5.wav rakit/vo5.wav
for f in rakit/vo*.wav; do echo -n "$f: "; ffprobe -v error -show_entries format=duration -of csv=p=0 "$f"; done

blok() { # nama
  ffmpeg -y -v error -framerate 24 -i "$F/$1_r_%04d.jpg" \
    -vf "scale=720:1280,format=yuv420p" \
    -c:v libx264 -preset medium -crf 19 "rakit/$1.mp4"
}
for b in s1 s2 s3 s4 s5; do blok $b; done
printf "file 's1.mp4'\nfile 's2.mp4'\nfile 's3.mp4'\nfile 's4.mp4'\nfile 's5.mp4'\n" > rakit/list_all.txt
ffmpeg -y -v error -f concat -safe 0 -i rakit/list_all.txt -c copy rakit/video.mp4
echo -n "video gabungan: "; ffprobe -v error -show_entries format=duration -of csv=p=0 rakit/video.mp4

# Peta waktu (dtk): s1 0-6,2 | s2 6,2-12,2 | s3 12,2-18,8 | s4 18,8-26,2 | s5 26,2-38,6
# VO: vo1 @0,50 | vo2 @6,65 | vo3 @12,65 | vo4 @19,25 | vo5 @26,65
# Overlay: o1 0-6,2 | o2 6,2-12,2 | o3 12,2-18,8 | o4 18,8-26,2 | o5 26,2-38,6
ffmpeg -y -v error -i rakit/video.mp4 \
  -i $O/o1_hook.png -i $O/o2_madura.png -i $O/o3_warteg.png -i $O/o4_galatama.png -i $O/o5_cara.png \
  -i rakit/vo1.wav -i rakit/vo2.wav -i rakit/vo3.wav -i rakit/vo4.wav -i rakit/vo5.wav \
  -filter_complex "\
[0:v][1:v]overlay=0:0:enable='between(t,0,6.2)'[v1];\
[v1][2:v]overlay=0:0:enable='between(t,6.2,12.2)'[v2];\
[v2][3:v]overlay=0:0:enable='between(t,12.2,18.8)'[v3];\
[v3][4:v]overlay=0:0:enable='between(t,18.8,26.2)'[v4];\
[v4][5:v]overlay=0:0:enable='between(t,26.2,38.6)'[v5];\
[v5]fade=t=out:st=38.0:d=0.6,format=yuv420p[vout];\
[6:a]adelay=500:all=1[a1];\
[7:a]adelay=6650:all=1[a2];\
[8:a]adelay=12650:all=1[a3];\
[9:a]adelay=19250:all=1[a4];\
[10:a]adelay=26650:all=1[a5];\
[a1][a2][a3][a4][a5]amix=inputs=5:normalize=0,apad=whole_dur=38.6,afade=t=out:st=38.0:d=0.6[aout]" \
  -map "[vout]" -map "[aout]" -c:v libx264 -preset medium -crf 19 \
  -c:a aac -b:a 192k -movflags +faststart -t 38.6 voting_usulan.mp4
ffprobe -v error -show_entries stream=width,height,r_frame_rate,codec_name -show_entries format=duration,size -of default=noprint_wrappers=1 voting_usulan.mp4
echo RAKIT_VT_SELESAI
