P=/tmp/g3d/v/bin/python; set -e; cd /tmp/dr
$P join.py | tail -1; $P pieces.py | tail -1; $P thin.py | tail -1; $P unwrap.py; $P paint.py | grep -v denim; $P finish.py; $P vw.py
