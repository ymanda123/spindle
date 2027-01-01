set -e; cd /tmp/rk; python3 pieces.py|tail -1; python3 thin.py|tail -1; python3 unwrap.py; python3 paint.py|tail -1; python3 finish.py; python3 view.py ${1:-hb}
