# Release audit

- Source basis: entrant's integrated `MOIRAI_Submission_Review.zip`.
- Byte comparison against that ZIP: 158 source, runtime, tool, scenario, script and evidence files verified unchanged (historical UI files moved without content changes). The three active frontend files also matched the approved v3.12 update byte-for-byte.
- Removed obsolete frontend backup and generated Python caches; excluded generated build outputs. Moved incremental UI notes and obsolete optional browser harnesses into history directories; moved old UI screenshots/log into historical evidence. Current `make test` test modules remain unchanged.
- Updated README, setup, research results, codelab and submission/video copy. Added gitignore entries and asset attribution notes. No runtime or UI behavior changes; no tests or native results fabricated.
- Fresh Linux `make test`: 14 tests passed; `node --check web/app.js`: exit 0. Native tests are retained from entrant’s VM, not newly executed during packaging.
- Basic source/text credential-pattern scan found no obvious private key/token material; not an exhaustive security audit. Paths and loopback SSH configuration are not secrets. Entrant should review before making public.
- Unresolved at packaging: intermittent native stress/startup failures, rights confirmation for generated artwork/reference material, exact compiler revision for prior trials, publication and separate end-to-end codelab rehearsal.

## Public release follow-up

- Public release: [original release commit](https://github.com/tyunfei/MOIRAI/commit/aed3749e5b437bd7bbcc8a4ad0420dbf5382ef20). The [release host CI run](https://github.com/tyunfei/MOIRAI/actions/runs/49157263087) completed successfully: build, automated tests, benchmark and JavaScript syntax check.
- Native CLI rehearsal subsequently confirmed QNX identity, balanced admission (utility 160), valid policy acceptance, invalid utility rejection, normal recovery of both simulated wafers and the seeded benchmark. Full tutorial rehearsal is not established.
- Documentation polish adds a visual identity banner, judge-oriented navigation and clearer publication status. No tested runtime, UI, test or raw evidence change is intended.
- The entrant reports uploading the 2:58 video. Public video URL, rights and target-device footage eligibility remain to be confirmed. Native stress limitations remain unchanged.
