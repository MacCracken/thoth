# On agnos 1.57.18+ `fs_path` can be the identity: the kernel resolves relative paths from a per-process cwd

**Status:** 🟢 CLOSED in thoth 0.56.4 (2026-12-21): asks 1 and 2. `fs_has_cwd` asks `getcwd`#113 once, and `fs_path` is the identity where it
answers. Ask 3, deleting the seam, waits until no older kernel can run thoth: there it is the jail.
**Filed:** 2026-11-08, by agnos, closing agnos issue `2026-11-06-a-relative-path-has-no-working-directory` (filed from
thoth 0.55.1's hostile pass: `read_file("etc/secret.txt")` read `/etc/secret.txt` from a project directory).
**Affects:** thoth `src/util.cyr` — `_fs_no_cwd`, `fs_root`, `fs_path` and the header block "a target with no working
directory (0.55.1)", which quotes the agnos ABI rule this change reverses.

## What changed in agnos

Operator ruling 2026-11-08: **the agnos kernel keeps a working directory per process** (agnos 1.57.18,
`docs/development/agnos-userland-abi.md` § 3.2 rows 112–113 and the paragraph after the table, which now states the
reverse of "CWD is userland-owned"):

- **Every relative path every syscall takes resolves from the caller's cwd** — `open`#7, `stat`#33, `lstat`#102,
  `readlink`#70, `mkdir`#9, `unlink`#30, `rename`#31, `readdir`#81/#101, `statfs`#103, … and the program path of
  `spawn_path`#43 / `execwait`#37 — joined and cleaned lexically, never truncated (-1 past 4095 bytes).
- **`chdir`#112(path, len) → 0 / -1** and **`getcwd`#113(buf, cap) → length / -1** (the NUL written, not counted;
  `cap < length + 1` is -1 with nothing written).
- A child inherits its creator's cwd, and a `#43`/`#37` child is **seeded from a valid `PWD=`** in its env (absolute,
  an existing directory) — so thoth launched by agnsh from a project directory starts there, as on Linux.

## The ask

1. **Probe once and make `fs_path` the identity when the kernel has a cwd:** on `CYRIUS_TARGET_AGNOS`,
   `syscall(113, buf, 4096, 0, 0) >= 1` means agnos ≥ 1.57.18; set `_fs_no_cwd = 0` then (the Linux/macOS path:
   `fs_root()` answers 0, `fs_path(p)` is `p`). On -1 (agnos ≤ 1.57.17) keep 0.55.1's resolution against `$PWD`.
2. **The header block** in `src/util.cyr` says "AGNOS has no cwd, and none is to be added … A relative name is rooted at
   /". From agnos 1.57.18 both halves are false; the block should say the seam exists for agnos ≤ 1.57.17 only.
3. **Optional, once thoth requires agnos ≥ 1.57.18:** delete the seam and its 33 call sites (the issue's own count).

## Where the two can differ (why the probe matters, not just the version)

thoth's `_fs_root_from` refuses a `$PWD` holding a `..` component and treats the disk root as the project. The agnos
seed instead CLEANS a `PWD=` lexically (`/a/b/..` → `/a`) when the result is an existing directory, and ignores a
relative, missing or non-directory one (the child keeps its creator's cwd). With `fs_path` as the identity, thoth's
"project" is simply the kernel's cwd — `getcwd`#113 says which — exactly as on Linux. thoth's jail check (relative, no
`..`) then means the project directory on every target.

## Self-proving check

From agnsh on agnos 1.57.18, `cd /proj` (where `/proj/etc/secret.txt` does not exist but `/etc/secret.txt` does) and
run `thoth`: `read_file("etc/secret.txt")` must fail with fs_path as the identity — the kernel resolves it to
`/proj/etc/secret.txt`. (agnos's own gate for this is `scripts/smoke/cwd-smoke.sh`, clause ISSUE-NO-ROOT-SECRET.)

## Related

- cyrius `docs/development/issues/2026-11-08-agnos-sys-chdir-getcwd-112-113-peer.md` — `sys_chdir` answers -38 on
  agnos until the stdlib maps #112, and there is no `sys_getcwd` there; a raw `syscall(113, …)` works meanwhile.
