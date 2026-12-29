# full.sh [cloth]: everything after the first shape. The photos are private: ref/
cd /tmp/uc; B=/tmp/bv/bin/python; P=/tmp/g3d/v/bin/python
$B sculpt.py | tail -n 1; $P eyes.py; $P toply.py; $P mid.py
$B waist.py | tail -n 1; $P thin.py && $P unwrap.py | grep px && $P relief.py >/dev/null; $P paint.py | tail -n 1 && bash go.sh 1.15
