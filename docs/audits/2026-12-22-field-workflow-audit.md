# Field workflow review — 2026-12-22

Review branch only; do not merge until the Casteel field reviewer approves.

## Functional changes

- Charging: see the preceding commit in this branch. Equipment-specific targets and conditional guidance, no unsupported heating charge verdict, correct model routing and line-set references.
- Exact fault lookup: index displayed code columns rather than arbitrary words in the first two columns. Numeric thermostat codes, slash-separated aliases, and printed underscores now resolve to a highlighted row with a diagnosis preview. Model queries in the reference library use the actual modal query; opening exact faults from the library no longer loses the highlight.
- Furnace fault charts retain original manual corrective actions and clearly distinguish newer bulletin checks. EEE and EAF do not go straight to a board or sensor replacement.
- Four manufacturer-authored bulletins are embedded as service cards: C-GN-OT-0077 Rev1 (EAF configuration), C-GN-OT-0078 Rev1 (furnace board checks), C-GN-OT-0092 (AMST blower/relay), C-GN-OT-0094 (PCBBF140S replacement part connector). The cards carry dates and direct distributor-hosted PDF links. Scope and applicability are stated rather than inferred for other models.
- Offline: Cloudflare's documented deployment has no build step, so the checked-in service worker must be restamped when assets change. The generated cache identity is checked by a regression test.

## Verification and boundaries

The browser suite covers charging, airflow, compressor checks, equipment lookups, fault and wiring references, DIP switches, zoning, bookmarks, temporary notes, offline reloads, cache updates and desktop/mobile navigation. New cases cover numeric and underscore fault-code aliases, reference-library routing, bulletin presence, updated fault rows, unique reference identities, all primary mobile tool routes and the actual offline asset stamp.

Browser and source checks do not reproduce electrical or refrigerant behavior on installed equipment. This is not a claim that every model, revision, field symptom, inaccessible dealer bulletin, or AHRI certificate has been independently verified. The printed equipment label, matching model-specific manual and current applicable service bulletin continue to govern field decisions.
