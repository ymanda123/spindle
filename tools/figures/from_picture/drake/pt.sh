cd /tmp/dr; P=/tmp/g3d/v/bin/python; $P paint.py | grep -E "unseen|rror"; $P finish.py; $P vw.py; python3 -c "
from PIL import Image
a=Image.open('/tmp/ref/vb.jpg'); a.crop((0,0,3000,720)).save('/tmp/ref/vb1.jpg',quality=92)"
