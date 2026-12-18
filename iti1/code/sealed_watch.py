"""Record every open/read/write/attribute event on the sealed held-out directory (plan v4 section 5).
  python3 -I -B sealed_watch.py SEALED_DIR LOG_FILE      (runs until killed; started and stopped by run_full.sh)
Uses Linux inotify through ctypes (no third-party package). Each event line: UTC time, event names, file name.
Before watching, it writes a snapshot (sha256 and stat times) of every file in the directory.
Note: inotify reports that a file was opened or read, not which process did it; the run's own held-out
evaluation is expected to open the sealed task file, and the build is expected to open nothing."""
import ctypes, ctypes.util, hashlib, os, struct, sys, time

d, logp = sys.argv[1], sys.argv[2]
log = open(logp, "a", buffering=1)
now = lambda: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
for f in sorted(os.listdir(d)):
    p = os.path.join(d, f)
    if os.path.isfile(p):
        st = os.stat(p)
        log.write(f"{now()} SNAPSHOT {f} sha256={hashlib.sha256(open(p, 'rb').read()).hexdigest()} "
                  f"atime={st.st_atime:.0f} mtime={st.st_mtime:.0f} ctime={st.st_ctime:.0f}\n")
# reading the files for the snapshot above is the watcher's own access; it happens before the watch starts

NAMES = {0x1: "ACCESS", 0x2: "MODIFY", 0x4: "ATTRIB", 0x8: "CLOSE_WRITE", 0x10: "CLOSE_NOWRITE", 0x20: "OPEN",
         0x40: "MOVED_FROM", 0x80: "MOVED_TO", 0x100: "CREATE", 0x200: "DELETE", 0x400: "DELETE_SELF", 0x800: "MOVE_SELF"}
libc = ctypes.CDLL(ctypes.util.find_library("c"), use_errno=True)
fd = libc.inotify_init()
if fd < 0:
    sys.exit("inotify_init failed")
wd = libc.inotify_add_watch(fd, d.encode(), 0xFFF)
if wd < 0:
    sys.exit("inotify_add_watch failed")
log.write(f"{now()} WATCH_START {d}\n")
while True:
    buf = os.read(fd, 65536); i = 0
    while i < len(buf):
        _wd, mask, _cookie, ln = struct.unpack_from("iIII", buf, i)
        name = buf[i + 16:i + 16 + ln].rstrip(b"\0").decode(errors="replace")
        ev = "|".join(n for b, n in NAMES.items() if mask & b) or hex(mask)
        log.write(f"{now()} {ev} {name or '.'}\n")
        i += 16 + ln
