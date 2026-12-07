yt-dlp -f "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]" -o "input.mp4" "https://www.youtube.com/watch?v=C2n-VArhXY0"


ffmpeg -i input.mp4 -filter_complex "[0:v]setpts=1.3333*PTS[v];[0:a]atempo=0.75[a]" -map "[v]" -map "[a]" output_0.75x.mp4
