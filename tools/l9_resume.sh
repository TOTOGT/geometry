#!/usr/bin/env bash
# l9_resume.sh -- resume L9 after the controlled 24 h stop. Read-checks first; edits only if every check passes.
# Does NOT: clean caches, change dependencies, start a second build, create servers.
set -u
SVC=l9-build
say(){ printf '\n== %s\n' "$*"; }
die(){ printf '\nABORT (nothing changed): %s\n' "$*"; exit 1; }
[ "$(id -u)" = 0 ] || die "run as root"

say "service unit"; systemctl cat "$SVC" --no-pager || die "unit $SVC not found"
say "state"; systemctl is-active "$SVC"; systemctl is-enabled "$SVC"

say "1. active compile workers (must be none)"
W=$(pgrep -af '(^|/)(lake|lean)( |$)' | grep -v pgrep || true)
[ -z "$W" ] && echo none || { echo "$W"; die "compile workers still active"; }

say "2. STOP file and status"
STOP=$(find / -xdev -maxdepth 5 -name STOP -type f 2>/dev/null | head -n1)
[ -n "$STOP" ] && echo "STOP at: $STOP" || die "no STOP file found"
ST=$(find / -xdev -maxdepth 6 -name status.txt 2>/dev/null | head -n1)
[ -n "$ST" ] && { echo "status file: $ST"; cat "$ST"; } || die "status.txt not found"
PR=$(dirname "$ST")/progress.txt; [ -f "$PR" ] && cat "$PR"

say "3. cause of STOP must be time only"
FREE=$(df -BG --output=avail / | tail -1 | tr -dc 0-9)
echo "free disk now: ${FREE}G (guard threshold 8G)"
[ "$FREE" -ge 8 ] || die "disk below 8G: STOP may be disk-triggered"
grep -q 'elapsed 24\.0' "$ST" || die "status does not show elapsed 24.0x h"
echo "OK: elapsed >= 24 h and disk >= 8G => time limit only"

say "4. locate the 24 h guard setting"
ENVLINE=$(systemctl show "$SVC" -p Environment --value)
echo "unit Environment: $ENVLINE"
VAR=$(printf '%s\n' "$ENVLINE" | tr ' ' '\n' | grep -E '^[A-Za-z_]*(HOURS|HRS|MAX_H|RUNTIME)[A-Za-z_]*=24$' || true)
[ "$(printf '%s\n' "$VAR" | grep -c .)" = 1 ] || { 
  echo "Guard not a single 24-valued Environment variable. Candidate lines:"
  EX=$(systemctl show "$SVC" -p ExecStart --value | grep -oE 'path=[^ ;]+' | head -1 | cut -d= -f2)
  echo "ExecStart: $EX"; grep -nE '24|86400|HOURS|DEADLINE' "$EX" 2>/dev/null | head -20
  die "paste this output to Claude; the guard value was not edited"; }
NAME=${VAR%%=*}; echo "guard variable: $NAME=24"

say "5. back up, then extend guard to 72 h via systemd drop-in"
mkdir -p /root/l9-resume-backup && cp -a /etc/systemd/system/"$SVC".service* /root/l9-resume-backup/ 2>/dev/null
cp -a "$ST" "$PR" /root/l9-resume-backup/ 2>/dev/null
mkdir -p /etc/systemd/system/"$SVC".service.d
printf '[Service]\nEnvironment=%s=72\n' "$NAME" > /etc/systemd/system/"$SVC".service.d/override-72h.conf
systemctl daemon-reload
systemctl show "$SVC" -p Environment --value | tr ' ' '\n' | grep "^$NAME="

say "6. remove STOP and resume through the service"
mv "$STOP" /root/l9-resume-backup/STOP.removed
systemctl start "$SVC"; sleep 30
systemctl is-active "$SVC"; systemctl status "$SVC" --no-pager | head -12
pgrep -af '(^|/)(lake|lean)( |$)' | head -5
echo; cat "$ST"; [ -f "$PR" ] && cat "$PR"
journalctl -u "$SVC" --no-pager -n 15
echo; echo "DONE: resumed. Backups in /root/l9-resume-backup"
