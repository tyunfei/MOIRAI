# Release audit

- Source basis: entrant's integrated `MOIRAI_Submission_Review.zip`.
- Byte comparison against that ZIP: 158 source, runtime, tool, scenario, script and evidence files verified unchanged (historical UI files moved without content changes). The three active frontend files also matched the approved v3.12 update byte-for-byte.
- Removed obsolete frontend backup and generated Python caches; excluded generated build outputs. Moved incremental UI notes and obsolete optional browser harnesses into history directories; moved old UI screenshots/log into historical evidence. Current `make test` test modules remain unchanged.
- Updated README, setup, research results, codelab and submission/video copy. Added gitignore entries and asset attribution notes. No runtime or UI behavior changes; no tests or native results fabricated.
- Fresh Linux `make test`: 14 tests passed; `node --check web/app.js`: exit 0. Native tests are retained from entrant’s VM, not newly executed during packaging.
- Basic source/text credential-pattern scan found no obvious private key/token material; not an exhaustive security audit. Paths and loopback SSH configuration are not secrets. Entrant should review before making public.
- Unresolved: intermittent native stress/startup failures, rights confirmation for generated artwork/reference material, exact compiler revision for prior trials, public repository and video publication, and separate end-to-end codelab rehearsal.
