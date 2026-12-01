#!/bin/bash
# Rakit video Dua Warung Negara Merdu — capture ALIENWARE (GPU), resep VT/Ep8.
# Resample nearest-timestamp ke 24fps (duplikasi murni). TANPA minterpolate,
# TANPA setpts, TANPA atempo (semua VO muat di bloknya).
# VO lokal terukur: seg1 4,01 | seg2 4,99 | seg3 6,52 | seg4 4,75 | seg5 9,62.
# Blok: s1 6,4 | s2 7,0 | s3 8,6 | s4 6,8 | s5 12,2 = 41,0 dtk.
set -e
cd ~/workspace/pinarak/konten/dua-warung
F=frames_dwr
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

# Peta waktu (dtk): s1 0-6,4 | s2 6,4-13,4 | s3 13,4-22,0 | s4 22,0-28,8 | s5 28,8-41,0
# VO: vo1 @0,45 | vo2 @6,85 | vo3 @13,85 | vo4 @22,45 | vo5 @29,25
# Overlay: o1 0-6,4 | o2 6,4-13,4 | o3 13,4-22,0 | o4 22,0-28,8 | o5 28,8-41,0
ffmpeg -y -v error -i rakit/video.mp4 \
  -i $O/o1_hook.png -i $O/o2_warteg.png -i $O/o3_madura.png -i $O/o4_sekolah.png -i $O/o5_voting.png \
  -i rakit/vo1.wav -i rakit/vo2.wav -i rakit/vo3.wav -i rakit/vo4.wav -i rakit/vo5.wav \
  -filter_complex "\
[0:v][1:v]overlay=0:0:enable='between(t,0,6.4)'[v1];\
[v1][2:v]overlay=0:0:enable='between(t,6.4,13.4)'[v2];\
[v2][3:v]overlay=0:0:enable='between(t,13.4,22.0)'[v3];\
[v3][4:v]overlay=0:0:enable='between(t,22.0,28.8)'[v4];\
[v4][5:v]overlay=0:0:enable='between(t,28.8,41.0)'[v5];\
[v5]fade=t=out:st=40.4:d=0.6,format=yuv420p[vout];\
[6:a]adelay=450:all=1[a1];\
[7:a]adelay=6850:all=1[a2];\
[8:a]adelay=13850:all=1[a3];\
[9:a]adelay=22450:all=1[a4];\
[10:a]adelay=29250:all=1[a5];\
[a1][a2][a3][a4][a5]amix=inputs=5:normalize=0,apad=whole_dur=41.0,afade=t=out:st=40.4:d=0.6[aout]" \
  -map "[vout]" -map "[aout]" -c:v libx264 -preset medium -crf 19 \
  -c:a aac -b:a 192k -movflags +faststart -t 41.0 dua_warung.mp4
ffprobe -v error -show_entries stream=width,height,r_frame_rate,codec_name -show_entries format=duration,size -of default=noprint_wrappers=1 dua_warung.mp4
echo RAKIT_DW_SELESAI
