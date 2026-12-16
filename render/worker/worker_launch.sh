#!/usr/bin/env bash
# worker_launch.sh [--dir calls/<call_id>] [--call <read link of call.json>]
#                  | --session --slot <id> --uid <2001..2004> --memory-mib <m> | --fence-check:
# the root steps of one render call or one session slot.
#
# The gateway starts this once per call, as root. On ACA it has written the call file into the call's own folder,
# /work/calls/<call_id>/call.json, and passes --dir calls/<call_id>: several calls may run on one shared machine at
# once, each in its own folder (render_worker.py's module docstring). On Batch it passes --call, where the call file
# waits behind a signed link, and the folder is /work itself. In order:
#   1. the folder's previous exit marker goes;
#   2. /dev/shm is remounted at 2 GiB (Chromium inside vk render, web.capture and the verifier's replay needs it);
#   3. render_worker.py code has the row's pack install the input the call's row installs, when it names one (fetched
#      by its link, its sha256 checked); one that differs answers CODE_BUNDLE_MISMATCH in result.json itself and this
#      script stops;
#   4. the driver runs as root with no credential: it alone reads the folder's call.json (0600) and run/ (0700), and it
#      starts the op as uid 1000 with no capability, as pid 1 of its own PID namespace (render_worker.ISOLATE), on a
#      tree, an op/ working folder, HOME and TMPDIR it hands to uid 1000 just before, with op_call.json (the call's
#      members and input hashes, no link) to read (design v8 section 5, control 8).
# A session is always a slot (the bare --session form, one session per machine, went after slots went live):
# with --session --slot <id> the session is one of several on one machine (design note 24, slice 6a): the gateway has
# written /work/slots/<id>/work/session.json. The slot's folder alone goes to its uid (chmod 700, so no other slot reads
# it; /work stays root's), the slot enters its own memory cgroup under /sys/fs/cgroup/render-slots/ when the machine
# allows one (the answer, cgroup or none, goes to /work/run/<id>.session.fence), and session_server.py serve --root
# /work/slots/<id> runs as pid 1 of its own PID and mount namespace (--kill-child: it ends when this launcher ends),
# with its own /tmp and /dev/shm tmpfs, as the slot's uid with no group, capability or new privilege. The machine's
# /dev/shm and /work/session.json are left alone.
# --fence-check alone prints cgroup when a throwaway memory cgroup can be made and entered here, else none; exit 0.
set -euo pipefail

slots_cgroup=/sys/fs/cgroup/render-slots

# fence_group NAME BYTES: makes $slots_cgroup/NAME with memory.max BYTES; fails quietly where the machine allows none.
fence_group() {
  { mkdir -p "$slots_cgroup" \
      && echo +memory > "$slots_cgroup/cgroup.subtree_control" \
      && mkdir -p "$slots_cgroup/$1" \
      && echo "$2" > "$slots_cgroup/$1/memory.max"; } 2>/dev/null
}

refuse() { echo "worker_launch.sh: $1" >&2; exit 2; }

call=()
dir=()
session=0
slot=""
uid=""
memory_mib=""
fence_check=0
argc=$#
while [ "$#" -gt 0 ]; do
  case "$1" in
    --call)
      [ -n "${2:-}" ] || { echo "worker_launch.sh: --call needs the call file's read link" >&2; exit 2; }
      call=(--call "$2"); shift 2 ;;
    --dir)
      case "${2:-}" in
        calls/[A-Za-z0-9_-]*) ;;
        *) echo "worker_launch.sh: --dir is calls/<call_id>" >&2; exit 2 ;;
      esac
      case "$2" in *[!A-Za-z0-9_/-]*|*/*/*) echo "worker_launch.sh: --dir is calls/<call_id>" >&2; exit 2 ;; esac
      dir=(--dir "$2"); shift 2 ;;
    --session)
      session=1; shift ;;
    --slot)
      [[ "${2:-}" =~ ^[A-Za-z0-9_-]{1,64}$ ]] || refuse "--slot is 1 to 64 of A-Z a-z 0-9 _ -"
      slot="$2"; shift 2 ;;
    --uid)
      case "${2:-}" in 2001|2002|2003|2004) ;; *) refuse "--uid is a slot user, 2001 to 2004" ;; esac
      uid="$2"; shift 2 ;;
    --memory-mib)
      [[ "${2:-}" =~ ^[1-9][0-9]{0,8}$ ]] || refuse "--memory-mib is a positive whole number of MiB"
      memory_mib="$2"; shift 2 ;;
    --fence-check)
      fence_check=1; shift ;;
    *)
      refuse "the only options are --dir calls/<call_id>, --call <url>, --session --slot <id> --uid <n> --memory-mib <m> and --fence-check" ;;
  esac
done

if [ "$fence_check" = 1 ]; then
  [ "$argc" = 1 ] || refuse "--fence-check takes no other option"
  probe="fence-check-$$"
  if fence_group "$probe" 67108864 && sh -c "echo \$\$ > '$slots_cgroup/$probe/cgroup.procs'" 2>/dev/null; then
    answer=cgroup
  else
    answer=none
  fi
  rmdir "$slots_cgroup/$probe" 2>/dev/null || true
  echo "$answer"
  exit 0
fi
[ "$session" = 0 ] || [ -n "$slot" ] || refuse "--session goes with --slot <id> --uid <n> --memory-mib <m>"
if [ -n "$slot$uid$memory_mib" ]; then
  [ -n "$slot" ] || refuse "--uid and --memory-mib go with --session --slot"
  [ "$session" = 1 ] || refuse "--slot goes with --session"
  [ "${#dir[@]}" = 0 ] && [ "${#call[@]}" = 0 ] || refuse "--slot does not take --dir or --call"
  [ -n "$uid" ] && [ -n "$memory_mib" ] || refuse "--slot needs --uid and --memory-mib"
  mkdir -p /work/run "/work/slots/$slot/work" "/work/slots/$slot/opt/render"
  [ ! -f /opt/render/IMAGE.json ] || cp /opt/render/IMAGE.json "/work/slots/$slot/opt/render/IMAGE.json"
  chmod 700 "/work/slots/$slot"
  chown -R "$uid:$uid" "/work/slots/$slot"
  fence=none
  if fence_group "slot-$slot" "$((memory_mib * 1048576))" \
      && echo $$ > "$slots_cgroup/slot-$slot/cgroup.procs" 2>/dev/null; then
    fence=cgroup
  fi
  echo "$fence" > "/work/run/$slot.session.fence"
  shm_mib=$((memory_mib / 4))
  [ "$shm_mib" -le 2048 ] || shm_mib=2048
  [ "$shm_mib" -ge 1 ] || shm_mib=1
  exec unshare --mount --pid --fork --kill-child --mount-proc /bin/bash -c '
    set -e
    mount -t tmpfs -o "size=${1}m,mode=1777,nosuid,nodev" tmpfs /tmp
    mount -t tmpfs -o "size=${1}m,mode=1777,nosuid,nodev" tmpfs /dev/shm
    exec setpriv --reuid "$2" --regid "$2" --clear-groups --no-new-privs --inh-caps=-all --bounding-set=-all \
      env USER="slot$(($2 - 2000))" LOGNAME="slot$(($2 - 2000))" \
      python3 /opt/render/session_server.py serve --root "/work/slots/$3"' slot "$shm_mib" "$uid" "$slot"
fi

folder=/work${dir[1]:+/${dir[1]}}
mkdir -p /work/run /work/home /work/tmp /work/project "$folder/run" "$folder/scratch"
rm -f "$folder/run/call.exit"
mount -o remount,size=2G /dev/shm
python3 /opt/render/render_worker.py code "${dir[@]+"${dir[@]}"}" "${call[@]+"${call[@]}"}" || exit $?
chmod 700 "$folder/run"
[ ! -e "$folder/call.json" ] || chmod 600 "$folder/call.json"
exec python3 /opt/render/render_worker.py call "${dir[@]+"${dir[@]}"}"
