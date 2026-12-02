#!/bin/bash
# L9 first-boot resume on the VX1 64-vCPU restore. Checks first; writes a report to the status web dir.
exec >> /root/l9-boot.log 2>&1
sleep 90
SVC=l9-build
ST=$(find / -xdev -maxdepth 6 -name status.txt 2>/dev/null | head -n1)
WEB=$(dirname "${ST:-/root}")
R="$WEB/bootreport.txt"; : > "$R"
rep(){ echo "$(date -u +%FT%TZ) $*" | tee -a "$R"; }
rep "host $(hostname) nproc=$(nproc) mem_avail_MB=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) free_disk=$(df -BG --output=avail / | tail -1)"
systemctl cat $SVC >/dev/null 2>&1 || { rep "ABORT no unit $SVC"; exit 1; }
if pgrep -f '(^|/)(lake|lean)( |$)' >/dev/null; then rep "ABORT workers already running (no duplicate build)"; exit 1; fi
STOP=$(find / -xdev -maxdepth 5 -name STOP -type f 2>/dev/null | head -n1)
[ -n "$STOP" ] || { rep "ABORT no STOP file (state unclear); service left untouched"; exit 1; }
rep "status: $(cat "$ST" 2>/dev/null)"
grep -q 'elapsed 24\.0' "$ST" || { rep "ABORT status not a 24 h time stop"; exit 1; }
ENVL=$(systemctl show $SVC -p Environment --value)
rep "unit env: $ENVL"
GV=$(echo "$ENVL" | tr ' ' '\n' | grep -E '^[A-Za-z_]*(HOURS|HRS|MAX_H|RUNTIME)[A-Za-z_]*=24$' | head -n1)
JV=$(echo "$ENVL" | tr ' ' '\n' | grep -E '^[A-Za-z_]*(JOBS|WORKERS|THREADS|CONCURRENCY)[A-Za-z_]*=[0-9]+$' | head -n1)
EX=$(systemctl show $SVC -p ExecStart --value | grep -oE 'path=[^ ;]+' | head -1 | cut -d= -f2)
rep "guard var: ${GV:-NOT FOUND}; jobs var: ${JV:-NOT FOUND}; exec: $EX; nproc-based: $(grep -c nproc "$EX" 2>/dev/null)"
[ -n "$GV" ] || { rep "ABORT guard variable not found; nothing changed"; exit 1; }
if [ -z "$JV" ] && ! grep -q nproc "$EX" 2>/dev/null; then rep "ABORT worker count not found; nothing changed"; exit 1; fi
mkdir -p /root/l9-resume-backup; cp -a "$ST" "${WEB}/progress.txt" /etc/systemd/system/$SVC.service* /root/l9-resume-backup/ 2>/dev/null
D=/etc/systemd/system/$SVC.service.d; mkdir -p $D
{ echo "[Service]"; echo "Environment=${GV%%=*}=72"; [ -n "$JV" ] && echo "Environment=${JV%%=*}=64"; echo "RuntimeMaxSec=86400"; } > $D/override-vx1.conf
systemctl daemon-reload
mv "$STOP" /root/l9-resume-backup/STOP.removed
systemctl start $SVC; sleep 60
rep "service: $(systemctl is-active $SVC); workers: $(pgrep -fc '(^|/)(lean)( |$)'); $(cat "$ST" 2>/dev/null)"
rep "progress: $(cat "$WEB/progress.txt" 2>/dev/null)"
rep "DONE (RuntimeMaxSec=24h wall-clock cap; guard=72; jobs=${JV:+64}${JV:-nproc})"
