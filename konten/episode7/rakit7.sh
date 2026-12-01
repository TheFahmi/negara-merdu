#!/bin/bash
# Rakit Episode 7 Negara Merdu — capture ALIENWARE (GPU), resep Ep6.
# Resample nearest-timestamp ke 24fps (duplikasi murni). TANPA minterpolate,
# TANPA setpts. VO satu take per segmen (profil e076e62d); atempo hanya di
# audio: seg2 1.03 supaya ujungnya tidak menyeberang potongan S2->S3.
# Blok: s1 6.0 | a1 7.85 | a2 7.85 | b1 3.7 | t1 3.7 | m1 3.6 | p1 6.0 = 38.7 dtk.
set -e
cd ~/workspace/pinarak/konten/episode7
F=frames7r
O=overlay
V=voicestudio
mkdir -p rakit
cp $V/seg1.wav rakit/vo1.wav
ffmpeg -y -v error -i $V/seg2.wav -af atempo=1.03 rakit/vo2.wav
cp $V/seg3.wav rakit/vo3.wav
cp $V/seg4.wav rakit/vo4.wav
for f in rakit/vo*.wav; do echo -n "$f: "; ffprobe -v error -show_entries format=duration -of csv=p=0 "$f"; done

blok() { # nama
  ffmpeg -y -v error -framerate 24 -i "$F/$1_r_%04d.jpg" \
    -vf "scale=720:1280,format=yuv420p" \
    -c:v libx264 -preset medium -crf 19 "rakit/$1.mp4"
}
for b in s1 a1 a2 b1 t1 m1 p1; do blok $b; done
printf "file 's1.mp4'\nfile 'a1.mp4'\nfile 'a2.mp4'\nfile 'b1.mp4'\nfile 't1.mp4'\nfile 'm1.mp4'\nfile 'p1.mp4'\n" > rakit/list_all.txt
ffmpeg -y -v error -f concat -safe 0 -i rakit/list_all.txt -c copy rakit/video.mp4
echo -n "video gabungan: "; ffprobe -v error -show_entries format=duration -of csv=p=0 rakit/video.mp4

# Peta waktu (dtk): s1 0-6.0 | a1 6.0-13.85 | a2 13.85-21.7 | b1 21.7-25.4 | t1 25.4-29.1 | m1 29.1-32.7 | p1 32.7-38.7
# VO: vo1 @0.3 | vo2 @6.2 | vo3 @22.0 | vo4 @33.1
# Overlay: o1 0-6.0 (sejak frame pertama) | o2 6.0-13.85 | o3 13.85-21.7 | o4 21.7-32.7 | o5 32.7-38.7
ffmpeg -y -v error -i rakit/video.mp4 \
  -i $O/o1_hook.png -i $O/o2_label47.png -i $O/o3_label48.png -i $O/o4_statistik.png -i $O/o5_cta.png \
  -i rakit/vo1.wav -i rakit/vo2.wav -i rakit/vo3.wav -i rakit/vo4.wav \
  -filter_complex "\
[0:v][1:v]overlay=0:0:enable='between(t,0,6.0)'[v1];\
[v1][2:v]overlay=0:0:enable='between(t,6.0,13.85)'[v2];\
[v2][3:v]overlay=0:0:enable='between(t,13.85,21.7)'[v3];\
[v3][4:v]overlay=0:0:enable='between(t,21.7,32.7)'[v4];\
[v4][5:v]overlay=0:0:enable='between(t,32.7,38.7)'[v5];\
[v5]fade=t=out:st=38.1:d=0.6,format=yuv420p[vout];\
[6:a]adelay=300:all=1[a1];\
[7:a]adelay=6200:all=1[a2];\
[8:a]adelay=22000:all=1[a3];\
[9:a]adelay=33100:all=1[a4];\
[a1][a2][a3][a4]amix=inputs=4:normalize=0,apad=whole_dur=38.7,afade=t=out:st=38.1:d=0.6[aout]" \
  -map "[vout]" -map "[aout]" -c:v libx264 -preset medium -crf 19 \
  -c:a aac -b:a 192k -movflags +faststart -t 38.7 episode7.mp4
ffprobe -v error -show_entries stream=width,height,r_frame_rate,codec_name -show_entries format=duration,size -of default=noprint_wrappers=1 episode7.mp4
echo RAKIT7_SELESAI
