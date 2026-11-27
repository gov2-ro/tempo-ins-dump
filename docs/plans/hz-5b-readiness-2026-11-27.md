# HZ-5b readiness on gov2-1 (2026-11-27)

The VPS session `ins-vps-2711` wrote this report from read-only commands, on behalf of the orchestrator
session. It installed nothing and changed nothing. The install steps are in `docs/plans/hz-5-record.md` §7.

## State

- `/opt/tempo` is a bind mount of the 15 GB Hetzner volume: 9.1 GB free (5.0 GB used: 2.1 GB swapfile,
  1.9 GB `~pax`, 0.87 GB releases, 0.22 GB backup). `/` has 6.6 GB free (it holds `/tmp`, `/var/log`).
- `~/g2-dev/tempo-ins-dump` is at eeb6837, 68 commits behind origin/main. HZ-5a exists only on origin/main.
- `tempo-api.service`: active, User=tempo, MemoryMax=1G, peak 243 MB. `current` → release of generation 24871b06.
  cloudflared active. `/opt/tempo/pipeline` does not exist. `/opt/tempo` is owned by pax.
- Node v22.23.5, Python 3.12.3 with venv, rsync 3.2.7. RAM 3.8 GB + 2 GB swap (on the volume).
- Sudo: `(root) NOPASSWD: /usr/bin/systemctl restart tempo-api` exists.

## Steps (record §7)

| Step | Gap |
|---|---|
| Pre-check | DreamHost ssh test not run (no `STATIC_SSH`). |
| 1 Folders under `/opt/tempo/pipeline` | None (pax owns `/opt/tempo`). |
| 2 Pipeline venv | Not created; about 0.6–0.9 GB (estimate). |
| 3 Code checkout + `.env` | No checkout; no `.env`; `STATIC_SSH`/`STATIC_ROOT` values needed. |
| 4 Seed `pipeline/data` from the Mac | Not seeded (about 0.55 GB without raw CSVs; Mac: corpus 456 MB, 2-metas 36 MB). Then `refresh-run.py --dry-run`, a 3-code rehearsal, `promote.sh` without `--apply`. |
| 5 `TEMPO_NOTIFY_URL` | Owner picks (secret). |
| 6 DreamHost key for pax | Owner: host, user, root; authorize a key. |
| 7 Cron + log + logrotate | `/var/log/tempo` is `tempo:tempo` 0755; pax cannot write there, so bash cannot open the redirect and the cron line never runs `refresh-run.py` (only cron mail shows it). Needs sudo, or a log under `/opt/tempo/pipeline/logs`. |
| 8 Sudo for restart | None. |
| 9 Memory | Not measured on Linux. Night baseline about 0.6–0.7 GB; the Node gate about 2.2 GB peak (Mac RSS). |

## Disk

- After install, at rest: about 7.7 GB free; after the first promotion about 7.0–7.3 GB.
- During a run: about 5.4–5.8 GB free at the peak. `refresh-run.py` and `promote.sh` refuse below 5 GB, so the margin
  at promote time is about 0.5–0.8 GB.
- Risk: refresh-run keeps the 2 newest run folders, failed ones included (about 1.35 GB each). Two failed runs plus a new
  one go below 5 GB, and then every run is refused until someone prunes.
- The seed does not need `data/4-datasets/ro` (5.4 GB on the Mac): `refresh-run.py` lists it in `NOT_COPIED`, runs
  `update-pipeline.py --drop-csv`, and removes the run's `4-datasets` at the end. At most one matrix's CSV is on disk
  at a time. Seed from the Mac's sizes: about 0.49 GB.

## Answers from the code

1. `promote.sh --accept-failures` does not exist (unknown options exit 2). A `candidate_with_failures` run is
   promotable today with plain `--apply`.
2. `data.prev`: kept once; deleted at the next promotion. Nothing restores it automatically; a rollback through
   `current` swaps only the API release.

## Blockers

1. No `STATIC_SSH`/`STATIC_ROOT` and no DreamHost key: the static upload fails (`--no-static` works around it).
2. No seed: needs a Mac → VPS rsync.
3. The log path is not writable by pax.
4. Code version: a candidate copies `app/` from `pipeline/code`. The Mac has unpushed commits that touch `app/`, so
   a candidate built from origin/main would serve older app code than the live release. Push first.

## Decisions for the owner

1. Disk: grow the volume to 25–30 GB (recommended), free `~pax` on the volume (1.9 GB), or accept the thin margin /
   `--keep-runs 1`.
2. Node parity gate on the VPS (Node is installed; recommended, measured once with no Claude session running) or on the Mac.
3. Cron time: 03:00 Sunday overlaps 03:40 gas prices and 04:00 scrape-all; consider 01:00.
4. Log location: sudo-created `/var/log/tempo/refresh-run.log` + logrotate, or `/opt/tempo/pipeline/logs`.
5. Add `--accept-failures` to `promote.sh` (refuse `candidate_with_failures` without it)?
6. `data.prev`: keep one copy (today) or delete it after the next successful run.
7. Notify URL, and the DreamHost host/user/root.
8. Push the Mac's commits before the code checkout.
