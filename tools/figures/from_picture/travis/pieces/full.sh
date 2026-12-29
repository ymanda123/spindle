cd /tmp/ua; B=/tmp/bv/bin/python; P=/tmp/g3d/v/bin/python
[ "$1" = cloth ] && $B leather.py .09 40 50 pants.npz .014 >pants.log 2>&1
$B pieces.py | tail -n 1; $B waist.py | tail -n 1; $P thin.py && $P unwrap.py >/dev/null && $P relief.py >/dev/null && bash all.sh
