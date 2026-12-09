# DesignFirst 0.1.1 preservation audit

The release has one maintained English edition. The project-scoped Skill still works in the user's language. Its original Chinese release is independently installable from the tagged history or the two published archives. [Chinese v0.1.0 release](https://github.com/gonggong1234dyendui-crypto/designfirst/releases/tag/v0.1.0) · [Original commit](https://github.com/gonggong1234dyendui-crypto/designfirst/commit/872863165630fe6ef3a6e2d40c1fb104d4e080b2)

## Baseline and file inventory

The v0.1.0 tag snapshot, source release and two local copies of the public files agreed on all 51 paths and all 197,174 bytes. The nine installer members matched that source. Recovery was tested from a copy of the original project-level installation.

| Archived baseline | SHA-256 |
| --- | --- |
| Installer | `5190b5c51d1c6883e4691ae809423d4d79ef69621605db29e40b48528363cdfe` |
| Maintainer source | `13bd7f84a11738099ed6970af936c5779357206ff69674fa5145cd6a22d11042` |
| Retained tag snapshot | `50367019cfabbf1106c2b1ac72731a493c8e74d81d342bdd48109ed58c85819d` |

All 51 original paths remain. Twenty-two retain their exact bytes. The five new public files are this audit, the per-file inventory, the changelog, the release notes and the language regression tests. Each inventory row gives the original and current file hashes and identifies the contract reviewed. [Per-file comparison](FILES.tsv) · [Changes](CHANGELOG.md)

- The English entry and four complete English references occupy the original Skill paths. The record validator, two JSON templates and Apache license match their original bytes. The Skill has the original nine-file layout and can run from the same discovery path.
- Public guides, all four study briefs, the associated data, reuse notice, judge guide and formal protocol are in English. The study exercises the same reading, repair-queue, gauge-comparison and reservation tasks. The original notice's permissions are preserved. Both project and installer carry the full Apache-2.0 license.
- The native smoke app, prototypes, components, browser launcher and scenario assertions retain their original bytes. The historical testing record and its limitations remain in the verification guide. [Historical acceptance](TESTING.md)
- Historical study IDs depend on both the protocol and exact fixture bytes. The current planner and scorer support the old configuration with the external v0.1.0 source archive. They verify the archived hash manifest and guide, and recheck each fixture. The archive supplies the historical input, judge sheets retain their original schema and code from the supplied archive is never imported. A current study runs independently with the English corpus. [Commands for replay](evaluation/README.md)

## Behavioral contracts compared

| Area | Conditions and decisions retained |
| --- | --- |
| Scope | Use the user's language and respect supplied designs, system, license, accessibility and allowed scope. Non-UI tasks use the original project process. Probe a real piece of content before choosing a medium. Reproduce a limited repair in its component, revisit the same focus, width and action, then check a neighbor. Let the user decide on any expansion. |
| Full workflow | Establish representative content, path, boundary and unknowns. Identify a falsifiable uncertainty. Compare two genuinely different openable slices on the same content and assets when warranted, or one when the structure is settled. Observe the changing state, perform an action when relevant and keep, revise or reject. Make the implementation handoff, get one real path working in the target stack, then compare the main and error states with the selected prototype. Revisit a state after a fix. |
| Decisions | The first worthwhile choice permits one question. Show the previews, differences, recommendation and reason. Accept A, B, custom or explicit skip. A pending interactive reply remains pending. Advance authorization and an entry point demonstrably unable to receive input have distinct records. All seven `via` values and their relationships to `asked`, `response` and `selected` are retained. |
| Evidence and handoff | Preserve the seven capability checks, actual versus unattempted/unavailable evidence, screenshot capture versus visual inspection, and limits of static inspection or emulation. Record observer, viewport, state, method and actual endpoint. Distinguish self, inherited, fresh, human and absent review. Keep the isolated reviewer’s input restrictions, prototype selection, named writer, per-run attachment IDs and digests, fresh names on retries and separation of lasting rules from run evidence. |
| Record validation | Full and compact paths, handoff and delivery stages, visual and behavior outcomes, pending choices and cross-run asset rejection are preserved. Exit 0 covers pass or degraded, 1 invalid, 2 observed implementation issues. Three genuine historical records/stages returned the same results with both installed validators. |
| Teaching and media | The oral-history quotation stays with its speaker, the two similar cables have distinct stock states, and cancelling an audio edit must restore focus. The references retain trade-offs, examples of failure, real controls, selectable text, asset provenance and the option to revisit an abandoned assumption. |
| Experiment | Three arms, the frozen common A/B first draft, independent C, pilot isolation, four formal tasks, three independent batches, 24+16 minute defaults, zero external feedback rounds, fixed comparison skill and three judge identities remain. ID generation, device views, neutralized packages, missingness, failure lower bounds, equal-task aggregation, leave-one-task-out, traceable ratings and structural comparisons were checked. |

## Runtime context

Discovery exposes the name and short English description. Selecting the Skill loads its English entry. It routes the capability probe to the evidence reference, structural comparisons to the prototypes reference, record-keeping to the records reference, and teaching requests to the examples. The two JSON templates and validator script are resources for record operations. Maintainer documentation, study data, historical archives and verification evidence sit outside the installed directory.

| Installed text | UTF-8 bytes |
| --- | ---: |
| Discovery description value | 308 |
| Entire English SKILL.md including header | 5,551 |
| English entry body after front matter | 5,174 |
| Four individually addressable reference files combined | 18,764 |
| All five Markdown files in this release | 24,315 |
| Markdown in the unpublished bilingual candidate | 42,827 |

Removing the parallel edition and language routing eliminates 18,512 installed Markdown bytes compared with that candidate. It also removes 174 bytes from the English entry itself. References are loaded when relevant. Counting all installed bytes as tokens or as an automatic per-turn saving would overstate the effect. Actual token use depends on the host, model, reference reads, tool outputs and request. In one controlled Codex CLI 0.174.0-alpha.17 sample on gpt-6.2-astra, we compared the same one-word response task with and without explicit Skill selection. The host-reported changes in input tokens were +1,083 for the original Chinese release, +1,188 for the unpublished bilingual candidate and +1,150 for this release. The final sample was 38 below the candidate and 67 above the Chinese original. Those differences include host framing. In a separate records question, a read-only tool supplied the requested records reference and the response matched the machine fields. Native shell file reads were unavailable in that isolated trial. Development and validation had no imposed token budget. The study's original 24+16-minute comparison protocol continues to apply only to that experiment.

## Verification and limits

| Check | Result |
| --- | --- |
| Baseline replay | 19 record/release and 9 evaluation tests passed. The offline browser runner completed 51 assertions. |
| Local installation and packaging | 23 record/release/discovery and documentation tests passed. Two archives rebuilt byte-for-byte from a clean source extraction. The original nine-file installation was restored and rediscovered after a project-scoped upgrade. The Skill front matter passed the skill-creator validator. |
| Study pipeline | 12 tests exercise the current English release. Adding the original source runs 9 historical cases for 21 total. The seeded formal study preserves 36 slots and 90 structure pairs. A real historical plan was replayed. The original and current tools generated byte-identical synthetic pilot outputs, including anonymous judge ZIPs and scoring reports. |
| Browser smoke | Both versions exercised the same native reader, Web Component, keyboard operations and CSS viewports. All 51 assertion labels, captured states and reported geometry matched. Each run produced 13 PNGs. In an independent replay, 12 matched byte for byte and one pixel on the 360-pixel focus outline differed. The observer opened both images and confirmed the outline, wrapping and state. |
| Language and behavior | Isolated host sessions loaded each version explicitly and exercised user-language responses, the original transit rejection criterion, the compact repair and an interactive selection. Browser tests applied the generated CSS and replayed reservation and cancellation at 320 and 360 pixels. Both first English repairs missed an additional 340-pixel width. The same follow-up produced working 320/340/360 fixes in both versions. Both Chinese repairs covered all three widths. In Spanish both versions kept an unanswered choice pending and acted on explicit delegation. The original skill and translated source were examined for modality, prerequisites, branching, sequence, examples and review boundaries. |

Study tests use synthetic data. A human-rated comparison of 36 actual submissions is still outstanding. Host probes and sample repairs cover one configured Codex host. Browser tests use desktop Edge and emulated CSS viewports. Real mobile input, screen-reader speech, other browser engines, framework-specific React/Vue execution and full WCAG conformance remain outside those runs. Language trials sample English, Chinese and Spanish. Model responses and typography can vary across runs and languages. [Reproduction](TESTING.md) · [Smoke tests](smoke/README.md) · [Maintenance](MAINTENANCE.md)
