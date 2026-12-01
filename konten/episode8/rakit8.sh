#!/bin/bash
# Rakit Episode 8 Negara Merdu — capture ALIENWARE (GPU), resep Ep7.
# Resample nearest-timestamp ke 24fps (duplikasi murni). TANPA minterpolate,
# TANPA setpts. VO satu take per segmen (profil e076e62d); seg1 & seg4 memakai
# ulang berkas Ep7. Semua VO muat di bloknya tanpa atempo:
# seg1 5,28 | seg2 9,61 | seg3 11,44 | seg4 4,03.
# Blok: s1 6,5 | a1 10,7 | b1 4,0 | t1 4,0 | m1 4,0 | p1 6,5 = 35,7 dtk.
set -e
cd ~/workspace/pinarak/konten/episode8
F=frames8r
O=overlay
V=voicestudio
mkdir -p rakit
cp $V/seg1.wav rakit/vo1.wav
cp $V/seg2.wav rakit/vo2.wav
cp $V/seg3.wav rakit/vo3.wav
cp $V/seg4.wav rakit/vo4.wav
for f in rakit/vo*.wav; do echo -n "$f: "; ffprobe -v error -show_entries format=duration -of csv=p=0 "$f"; done

blok() { # nama
  ffmpeg -y -v error -framerate 24 -i "$F/$1_r_%04d.jpg" \
    -vf "scale=720:1280,format=yuv420p" \
    -c:v libx264 -preset medium -crf 19 "rakit/$1.mp4"
}
for b in s1 a1 b1 t1 m1 p1; do blok $b; done
printf "file 's1.mp4'\nfile 'a1.mp4'\nfile 'b1.mp4'\nfile 't1.mp4'\nfile 'm1.mp4'\nfile 'p1.mp4'\n" > rakit/list_all.txt
ffmpeg -y -v error -f concat -safe 0 -i rakit/list_all.txt -c copy rakit/video.mp4
echo -n "video gabungan: "; ffprobe -v error -show_entries format=duration -of csv=p=0 rakit/video.mp4

# Peta waktu (dtk): s1 0-6,5 | a1 6,5-17,2 | b1 17,2-21,2 | t1 21,2-25,2 | m1 25,2-29,2 | p1 29,2-35,7
# VO: vo1 @0,4 | vo2 @6,9 | vo3 @17,5 | vo4 @29,6
# Overlay: o1 0-6,5 (sejak frame pertama) | o2 6,5-17,2 | o4 17,2-29,2 | o5 29,2-35,7
ffmpeg -y -v error -i rakit/video.mp4 \
  -i $O/o1_hook.png -i $O/o2_label49.png -i $O/o4_statistik.png -i $O/o5_cta.png \
  -i rakit/vo1.wav -i rakit/vo2.wav -i rakit/vo3.wav -i rakit/vo4.wav \
  -filter_complex "\
[0:v][1:v]overlay=0:0:enable='between(t,0,6.5)'[v1];\
[v1][2:v]overlay=0:0:enable='between(t,6.5,17.2)'[v2];\
[v2][3:v]overlay=0:0:enable='between(t,17.2,29.2)'[v3];\
[v3][4:v]overlay=0:0:enable='between(t,29.2,35.7)'[v4];\
[v4]fade=t=out:st=35.1:d=0.6,format=yuv420p[vout];\
[5:a]adelay=400:all=1[a1];\
[6:a]adelay=6900:all=1[a2];\
[7:a]adelay=17500:all=1[a3];\
[8:a]adelay=29600:all=1[a4];\
[a1][a2][a3][a4]amix=inputs=4:normalize=0,apad=whole_dur=35.7,afade=t=out:st=35.1:d=0.6[aout]" \
  -map "[vout]" -map "[aout]" -c:v libx264 -preset medium -crf 19 \
  -c:a aac -b:a 192k -movflags +faststart -t 35.7 episode8.mp4
ffprobe -v error -show_entries stream=width,height,r_frame_rate,codec_name -show_entries format=duration,size -of default=noprint_wrappers=1 episode8.mp4
echo RAKIT8_SELESAI
