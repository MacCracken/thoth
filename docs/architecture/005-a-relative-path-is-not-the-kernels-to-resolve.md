# 005 — A relative path is only as good as the kernel's working directory

> Non-obvious invariant — *what's true about the code*. Since 0.55.1: every path thoth treats as project-relative goes through `fs_path`
> (`src/util.cyr`) before it reaches the filesystem, and every "is this a link?" goes through `fs_is_link`.

A jail that says "relative, with no `..`" only means "the project" where the kernel supplies the project. AGNOS had no working directory before its 1.57.18: a relative name was rooted at `/`, so the project was the disk, and thoth shipped that way until the first hostile pass there. `read_file("etc/x")` read `/etc/x`.

So a tool works in two steps:

1. **Check the spelling.** `_project_read_ok`, `_project_jail_ok`, `_project_sensitive` and `_project_git_path` read the path as the model wrote it. They are pure, and they must stay relative: the checks are about what was asked for.
2. **Resolve, then touch the disk.** `fs_path(path)` gives the path the filesystem gets. Use it on every `file_*`, `is_dir`, `xstat`, `xunlink` and listing call. Keep the relative spelling for messages, the checkpoint table and the edit log.

## Which kernels need it

`fs_has_cwd` asks once. On AGNOS that is `getcwd#113`; everywhere else the answer is yes.

| The kernel | `fs_path("a.txt")` | `fs_root()` | `fs_enter(dir)` |
|---|---|---|---|
| Has a cwd: Linux, macOS, Windows, AGNOS from 1.57.18 | `a.txt` | 0 | `chdir`, and what thoth starts inherits it |
| Has none: AGNOS to 1.57.17 | `$PWD/a.txt` | `$PWD` | the root moves instead |

A kernel that gives any other answer counts as having none, so the jail stays on `$PWD`. **Do not delete the seam while an AGNOS older than 1.57.18 can run thoth**: there it is the jail, and without it the disk root is the project again.

`_project_no_symlink` resolves for itself, and skips `$PWD`'s own spelling: that part is the operator's. A library that opens a path of its own gets the root too: `git_repo_open` hands `fs_root()` to `sit_repo_open`, because `.` is the disk root where there is no cwd.

On a kernel with a cwd `fs_path` is the identity, so a call site that forgets it passes every suite and every current AGNOS. **`test_fs_no_cwd` flips `_fs_no_cwd` so the logic runs on every lane**, and the proof is the jail class of `./scripts/agnos-run.sh --hostile` on an older kernel ([how](../guides/verification-pass.md#the-ring-3-smoke)). A new tool that reads a path belongs in both.

`fs_path` never falls back to the relative form, on an oversized path or a failed allocation. Where there is no cwd that fallback is the same name at the disk root.

An AGNOS child started with a `PWD=` in its environment begins **there**, and not where its parent is. A command thoth starts on AGNOS must carry the session's directory in `PWD`, or none.
