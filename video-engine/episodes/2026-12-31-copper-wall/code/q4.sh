while ps -p 21336 > /dev/null; do sleep 1; done
mv frames/s/E.tmp_depth.png frames/s/E_depth.png; mv frames/s/E.tmp.png frames/s/E.png
sh code/render.sh H:40 G:45 I:36
