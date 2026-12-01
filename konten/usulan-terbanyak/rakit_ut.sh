#!/bin/bash
# Rakit video Usulan Terbanyak Negara Merdu — capture ALIENWARE (GPU), resep Ep8.
# Resample nearest-timestamp ke 24fps (duplikasi murni). TANPA minterpolate,
# TANPA setpts, TANPA atempo (semua VO muat di bloknya).
# VO lokal terukur: seg1 6,92 | seg2 5,25 | seg3 11,02 | seg4 9,07 | seg5 3,92.
# Blok: s1 8,6 | s2 6,8 | m1 4,4 | m2 4,4 | m3 4,4 | s4 11,2 | s5 5,8 = 45,6 dtk.
set -e
cd ~/workspace/pinarak/konten/usulan-terbanyak
F=frames_utr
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
for b in s1 s2 m1 m2 m3 s4 s5; do blok $b; done
printf "file 's1.mp4'\nfile 's2.mp4'\nfile 'm1.mp4'\nfile 'm2.mp4'\nfile 'm3.mp4'\nfile 's4.mp4'\nfile 's5.mp4'\n" > rakit/list_all.txt
ffmpeg -y -v error -f concat -safe 0 -i rakit/list_all.txt -c copy rakit/video.mp4
echo -n "video gabungan: "; ffprobe -v error -show_entries format=duration -of csv=p=0 rakit/video.mp4

# Peta waktu (dtk): s1 0-8,6 | s2 8,6-15,4 | m1 15,4-19,8 | m2 19,8-24,2 | m3 24,2-28,6 | s4 28,6-39,8 | s5 39,8-45,6
# VO: vo1 @0,50 | vo2 @9,05 | vo3 @15,80 | vo4 @29,10 | vo5 @40,30
# Overlay: o1 0-8,6 | o2 8,6-15,4 | o3 15,4-28,6 | o4 28,6-39,8 | o5 39,8-45,6
ffmpeg -y -v error -i rakit/video.mp4 \
  -i $O/o1_hook.png -i $O/o2_toko.png -i $O/o3_aturan.png -i $O/o4_warga50.png -i $O/o5_cta.png \
  -i rakit/vo1.wav -i rakit/vo2.wav -i rakit/vo3.wav -i rakit/vo4.wav -i rakit/vo5.wav \
  -filter_complex "\
[0:v][1:v]overlay=0:0:enable='between(t,0,8.6)'[v1];\
[v1][2:v]overlay=0:0:enable='between(t,8.6,15.4)'[v2];\
[v2][3:v]overlay=0:0:enable='between(t,15.4,28.6)'[v3];\
[v3][4:v]overlay=0:0:enable='between(t,28.6,39.8)'[v4];\
[v4][5:v]overlay=0:0:enable='between(t,39.8,45.6)'[v5];\
[v5]fade=t=out:st=45.0:d=0.6,format=yuv420p[vout];\
[6:a]adelay=500:all=1[a1];\
[7:a]adelay=9050:all=1[a2];\
[8:a]adelay=15800:all=1[a3];\
[9:a]adelay=29100:all=1[a4];\
[10:a]adelay=40300:all=1[a5];\
[a1][a2][a3][a4][a5]amix=inputs=5:normalize=0,apad=whole_dur=45.6,afade=t=out:st=45.0:d=0.6[aout]" \
  -map "[vout]" -map "[aout]" -c:v libx264 -preset medium -crf 19 \
  -c:a aac -b:a 192k -movflags +faststart -t 45.6 usulan_terbanyak.mp4
ffprobe -v error -show_entries stream=width,height,r_frame_rate,codec_name -show_entries format=duration,size -of default=noprint_wrappers=1 usulan_terbanyak.mp4
echo RAKIT_UT_SELESAI
