#!/bin/bash
# Rakit Drama "Warga Baru Keliling Negara" Negara Merdu — capture ALIENWARE (RTX 3070 Ti).
# Resample nearest-timestamp 24fps (duplikasi murni). TANPA minterpolate, TANPA setpts.
# VO satu take per segmen (Narator Pinarak e076e62d, semua peran); TANPA atempo:
# seg1 8,45 | seg2 4,31 | seg3 5,27 | seg4 4,99 | seg5 6,87.
# Blok: b1 10,5 | b2 7,0 | b3a 6,0 | b3b 7,2 | b4a 5,5 | b4b 7,0 | b5a 5,0 | b5b 4,5 = 52,7 dtk.
set -e
cd ~/workspace/pinarak/konten/drama-warga-baru
F=frames_dwr
O=overlay
V=voicestudio
mkdir -p rakit
for n in 1 2 3 4 5; do cp $V/seg$n.wav rakit/vo$n.wav; done
for f in rakit/vo*.wav; do echo -n "$f: "; ffprobe -v error -show_entries format=duration -of csv=p=0 "$f"; done

blok() {
  ffmpeg -y -v error -framerate 24 -i "$F/$1_r_%04d.jpg" \
    -vf "scale=720:1280,format=yuv420p" \
    -c:v libx264 -preset medium -crf 19 "rakit/$1.mp4"
}
for b in b1 b2 b3a b3b b4a b4b b5a b5b; do blok $b; done
printf "file 'b1.mp4'\nfile 'b2.mp4'\nfile 'b3a.mp4'\nfile 'b3b.mp4'\nfile 'b4a.mp4'\nfile 'b4b.mp4'\nfile 'b5a.mp4'\nfile 'b5b.mp4'\n" > rakit/list_all.txt
ffmpeg -y -v error -f concat -safe 0 -i rakit/list_all.txt -c copy rakit/video.mp4
echo -n "video gabungan: "; ffprobe -v error -show_entries format=duration -of csv=p=0 rakit/video.mp4

# Peta waktu: b1 0-10,5 | b2 10,5-17,5 | b3a 17,5-23,5 | b3b 23,5-30,7 | b4a 30,7-36,2 | b4b 36,2-43,2 | b5a 43,2-48,2 | b5b 48,2-52,7
# VO: vo1 @0,4 | vo2 @11,0 | vo3 @18,0 | vo4 @31,1 | vo5 @43,7
# Overlay: o1_judul 0-10,5 | o1_hook 0-6 | o2 10,5-17,5 | o3 17,5-30,7 | o4 30,7-43,2 | o5_cta 46,7-52,7
ffmpeg -y -v error -i rakit/video.mp4 \
  -i $O/o1_judul.png -i $O/o1_hook.png -i $O/o2_sambut.png -i $O/o3_bus.png -i $O/o4_krl.png -i $O/o5_cta.png \
  -i rakit/vo1.wav -i rakit/vo2.wav -i rakit/vo3.wav -i rakit/vo4.wav -i rakit/vo5.wav \
  -filter_complex "\
[0:v][1:v]overlay=0:0:enable='between(t,0,10.5)'[v1];\
[v1][2:v]overlay=0:0:enable='between(t,0,6)'[v2];\
[v2][3:v]overlay=0:0:enable='between(t,10.5,17.5)'[v3];\
[v3][4:v]overlay=0:0:enable='between(t,17.5,30.7)'[v4];\
[v4][5:v]overlay=0:0:enable='between(t,30.7,43.2)'[v5];\
[v5][6:v]overlay=0:0:enable='between(t,46.7,52.7)'[v6];\
[v6]fade=t=out:st=52.1:d=0.6,format=yuv420p[vout];\
[7:a]adelay=400:all=1[a1];\
[8:a]adelay=11000:all=1[a2];\
[9:a]adelay=18000:all=1[a3];\
[10:a]adelay=31100:all=1[a4];\
[11:a]adelay=43700:all=1[a5];\
[a1][a2][a3][a4][a5]amix=inputs=5:normalize=0,apad=whole_dur=53.6,afade=t=out:st=52.1:d=0.6[aout]" \
  -map "[vout]" -map "[aout]" -c:v libx264 -preset medium -crf 19 \
  -c:a aac -b:a 192k -movflags +faststart -t 52.7 drama_warga_baru.mp4
ffprobe -v error -show_entries stream=width,height,r_frame_rate,codec_name -show_entries format=duration,size -of default=noprint_wrappers=1 drama_warga_baru.mp4
echo RAKIT_DW_SELESAI
