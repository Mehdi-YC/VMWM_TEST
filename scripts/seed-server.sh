#!/usr/bin/env bash
# Start/stop the tiny local HTTP server that serves cloud-init NoCloud files
# to the guest through QEMU user-networking (10.0.2.2).
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

PIDFILE="$RUN_DIR/seed-http.pid"
LOGFILE="$LOG_DIR/seed-http.log"

case "${1:-}" in
  start)
    if [[ -f "$PIDFILE" ]] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
      info "seed HTTP server already running (pid $(cat "$PIDFILE"))"
      exit 0
    fi
    mkdir -p "$RUN_DIR" "$LOG_DIR"
    ( cd "$SEED_DIR" && exec python3 -B -m http.server "$SEED_HTTP_PORT" \
        --bind 127.0.0.1 >"$LOGFILE" 2>&1 ) &
    echo $! > "$PIDFILE"
    sleep 0.5
    kill -0 "$(cat "$PIDFILE")" 2>/dev/null || die "seed HTTP server failed to start (see $LOGFILE)"
    info "seed HTTP server on 127.0.0.1:$SEED_HTTP_PORT (pid $(cat "$PIDFILE"))"
    ;;
  stop)
    if [[ -f "$PIDFILE" ]]; then
      kill "$(cat "$PIDFILE")" 2>/dev/null || true
      rm -f "$PIDFILE"
    fi
    ;;
  *) die "usage: seed-server.sh start|stop" ;;
esac
