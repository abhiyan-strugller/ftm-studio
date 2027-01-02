#!/bin/sh
# pictures at 80 % size (enlarged in interp.look; compared side by side, no visible loss, half the time)
# every picture with two workers, every stretch composed next to it. Goes on where it stopped. FRM=rough RS=.35 W="1 2 3 4" TH=1 sh code/render_all.sh = quick rough run in its own folder
cd "$(dirname "$0")/.."; export RS=${RS:-.8}; PY=/home/user/ftm-studio/video-engine/.venv/bin/python; FRM=${FRM:-frames}; export FRM; mkdir -p $FRM/keys $FRM/prep
Q="S1a S7 S8 S2 S11 S16 S13 S10 S3 S5 S6 S9 S12 S14 S15 S17 S18 S4 S1b"; ALL=$($PY code/count.py 2>/dev/null | tail -1 | sed 's/.*} //')
$PY -u code/driver.py >> $FRM/driver.log 2>&1 & D=$!; n=0
for t in 1 2 3; do
  for k in $Q; do rmdir $FRM/lock/$k 2>/dev/null; done; P=""
  for i in ${W:-1 2}; do QUEUE="$Q" sh code/work.sh >> $FRM/worker$i.log 2>&1 & P="$P $!"; sleep ${GAP:-20}; done
  wait $P; n=$(ls $FRM/keys | grep -c "^S.*exr$"); echo "round $t: $n of $ALL pictures"; [ "$n" -ge "$ALL" ] && break
done
[ "$n" -ge "$ALL" ] || { kill $D; tail -3 $FRM/worker1.log; exit 1; }
wait $D; grep -c "^.* part " $FRM/driver.log
if grep -q FAILED $FRM/driver.log; then : > $FRM/driver.log; $PY -u code/driver.py >> $FRM/driver.log 2>&1; fi
! grep -q FAILED $FRM/driver.log && grep -q ALLDONE $FRM/driver.log
