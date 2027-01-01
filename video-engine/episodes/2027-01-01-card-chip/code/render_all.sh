#!/bin/sh
# every picture with two workers, every stretch composed next to it. Goes on where it stopped.
cd "$(dirname "$0")/.."; Q="S1a S1b S2a S2b S2c S3 S4 S5a S5b S6 S7 S8 S9 S10a S11 S12a S13 S14 S15 S16 S17 S18a S18b S19b"; ALL=1522; mkdir -p frames/keys
$PY -u code/driver.py >> frames/driver.log 2>&1 & D=$!
for t in 1 2 3; do
  rm -rf frames/lock; QUEUE="$Q" sh code/work.sh >> frames/worker1.log 2>&1 & A=$!
  sleep 25; QUEUE="$Q" sh code/work.sh >> frames/worker2.log 2>&1 & B=$!
  wait $A $B; n=$(ls frames/keys | grep -c "^S.*exr$"); echo "round $t: $n of $ALL pictures"; [ "$n" -ge $ALL ] && break
done
[ "$n" -ge $ALL ] || { kill $D; tail -3 frames/worker1.log; exit 1; }
wait $D; grep -c "^.* part " frames/driver.log
if grep -q FAILED frames/driver.log; then : > frames/driver.log; $PY -u code/driver.py >> frames/driver.log 2>&1; fi
! grep -q FAILED frames/driver.log && grep -q ALLDONE frames/driver.log
