n=$1; ffmpeg -y -loglevel error -framerate 30 -i fr/$n/%04d.jpg -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libsvtav1 -preset 6 -crf 36 -svtav1-params lp=2 -color_range tv -color_primaries bt709 -color_trc iec61966-2-1 -colorspace bt709 out/$n.avif 2>/dev/null
rm -rf wf/$n; mkdir -p wf/$n; ffmpeg -y -loglevel error -framerate 30 -i fr/$n/%04d.jpg -vf "fps=12,scale=860:-2:flags=lanczos" wf/$n/%04d.png; img2webp -loop 0 -kmin 0 -kmax 1 -lossy -q 48 -m 3 -d 83 wf/$n/*.png -o out/$n.webp >/dev/null; rm -rf wf/$n
echo "$n $(stat -f %z out/$n.avif) $(stat -f %z out/$n.webp)"
