# system-monitor-remote — Directives

Host agent that publishes System Monitor–compatible sensors for HA System Monitor Remote.

## Ownership
- **Computa-Rob** owns this host monitoring service. Masta-Rob only routes. Flag Rob only for policy changes.
- Before working on this project, read this file. Conflict = STOP and ask Rob. Safety always wins.

## Safety (always wins)
- No secrets in git. Bind/publish only on intended interfaces (prefer ZeroTier for server-to-server).

## Directives (priority order, highest first)
- Stay compatible with ha-system-monitor-remote.
- Prefer ZeroTier for host-to-HA traffic when both are estate boxes.

## Non-goals
- Not estate-shell; not a remote root shell.

## Standing rules that apply here
- No secrets in git. Nothing deployed without Rob's OK.
- All questions and approval requests must be cards (RULES.md #12). Every card ends with “Let’s Discuss.”

## Change log
- 2026-11-04 — Masta-Rob — Initial DIRECTIVES.md (Rob's OK: yes, pt1410u).
- 2026-12-10 — Rob — Ownership to Computa-Rob.
