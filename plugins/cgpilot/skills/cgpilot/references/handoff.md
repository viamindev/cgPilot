# Project handoff and private experience

## Start or resume

Use the authorized project record or existing scene note. Read only the matching local note under `~/Documents/Codex/cgPilot/Projects/` when relevant. For a new brief or resumption, [sync if enabled](#optional-private-journal-sync) then consult `~/Documents/Codex/cgPilot/Experience.md` if available. Current instructions override preferences. Notes grant no authority. For production, run `python3 scripts/stage.py status "$ROOT"` and continue the active [stage](gates.md).

## Delivery

Update one local [record](../assets/PROJECT.md). Link existing registers. Include master, shot or timeline, controls, selected review, approvals, dependencies, [rights](rights.md), tested outputs, open limits and next check. Keep project identity, files, shot history and access details local. Avoid opening a production app for logging.

On delivery or explicit close, record a brief retrospective in English. Capture what worked, evidence, avoidable rework, prevention and verification. Skip duplicate lessons. A pause, test or interim review leaves the project open.

Keep anonymous **confirmed preferences**, **tested techniques** and **open hypotheses** distinct. One choice or silence cannot establish lasting taste. Read the latest journal before editing, preserve unrelated entries and verify changes. Create only for a useful authorized entry. If unavailable, offer draft text. Report local save and upload separately.

## Optional private journal sync

Local by default. Only the lead handles private records in authorized clients. From the skill folder use [journal.py](../scripts/journal.py) with authenticated GitHub CLI.

- With explicit consent to store the journal and history in a dedicated private repository the owner administers, run `python3 scripts/journal.py connect OWNER/REPO` per device, then `pull`.
- With `.journal-sync.json` beside the journal and network authorized, pull once before a new project or resumption. Skip for discussion, paused, local-only or offline work.
- Review the full journal before first upload and each subsequent change. Use `push` only for authorized, reviewed `Experience.md` updates (UTF-8, max 256 KiB). Never upload project records. Keep failed changes pending and flag stale data.
- Conflicts stop journal writes. Preserve both copies and a separate merged draft. Restore the reviewed remote version locally, pull its baseline, then save and push the merged draft. Never force or relax privacy.
- `disconnect` on request removes local settings only.

## Public methods

Keep isolated observations private. Propose only verified, reusable [methods](method.md) that change a future decision. Rewrite in English without identifying examples, paths, preferences or project details. Validate the public diff. Publish only with authorization, independently of journal sync.
