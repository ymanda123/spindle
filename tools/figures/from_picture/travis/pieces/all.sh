cd /tmp/ua; P=/tmp/g3d/v/bin/python; $P paint.py | tail -1 && bash go.sh 1.15; (cd /tmp/tr; timeout 110 bash shot.sh >/dev/null 2>&1); python3 zz.py; python3 hd.py
