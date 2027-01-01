#!/bin/sh
# compose the remaining parts as soon as their stills are there
w(){ while [ ! -f frames/s/$1.png ]; do sleep 1; done; }
w D; sh code/parts.sh 2 15 444:535 535:625
w G; sh code/parts.sh 3 12 1167:1222 1222:1280 1280:1352 1352:1424
w K; sh code/parts.sh 4 0 797:843 843:889 889:935 935:980
echo ALLPARTS
