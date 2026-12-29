cd /tmp/va; P=/tmp/g3d/v/bin/python
$P shape.py 8 1 "" bd front,left,back,right > s1.log 2>&1
$P shape.py 8 1 h hd front,left,back,right > s2.log 2>&1
(cd /tmp/g3d; $P /tmp/va/dec.py 256 bd_1 hd_1 > /tmp/va/d1.log 2>&1); echo ok >> /tmp/va/d1.log
