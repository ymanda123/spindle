cd /tmp/va; P=/tmp/g3d/v/bin/python; set -e
cp join0.npz join.npz; cp full0.npz full.npz; /tmp/bv/bin/python chains.py | tail -1; $P plaits.py; $P thin.py | tail -1; $P unwrap.py; $P paint.py | tail -1
