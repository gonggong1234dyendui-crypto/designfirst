# Verification record

## Reproduce 0.1.1

Extract the maintainer source archive into an empty directory, enter `DesignFirst/` and run the commands below. The preservation audit identifies which behaviors were exercised and where the evidence ends. [0.1.1 audit](AUDIT.md)

```text
python -B tools/release.py pack
python -B tools/release.py verify dist/designfirst-0.1.1.zip
python -B -m unittest discover -s tests -v
python -B evaluation/test_bench.py
python -B evaluation/bench.py plan --phase formal --seed 8056331 --out .work/formal-en
node smoke/replay.mjs
python -B tools/release.py source
```

Use a new output directory each time you generate a plan. Version 0.1.1 locks the English content and protocol. To replay a historical plan with these tools, set `DESIGNFIRST_V010_SOURCE` to the extracted 0.1.0 `DesignFirst/` directory and use the original protocol or saved plan. A formal plan reserves output slots. Producing real entries and inviting judges are separate experiments. [Study and replay instructions](evaluation/README.md) · [Host discovery and invocation](MAINTENANCE.md) · [Browser replay and manual steps](smoke/README.md)

## Historical acceptance record for 0.1.0

These results were recorded on 2026-12-04. The isolated project used Windows 11 build 26200, Python 3.14.7, Node 24.22.1, Edge 158.0.4370.45 and codex-cli 0.171.0-alpha.13.2. The project installed no additional dependencies. Development and testing used the project's small, original materials. Pages opened from local files. The browser used a dedicated temporary profile and an OS-assigned loopback debugging port. The probe ran independently of production applications.

### Reproducible passes

| Check | Observed result for 0.1.0 | Reproduce with the 0.1.0 source |
| --- | --- | --- |
| Packaging and project installation, 3 tests | Checked 9 cleanly extracted files including the Apache-2.0 license, relative links, directory name and string version. Ran the installed script in a project path containing spaces. Wrong versions, missing references, extra files and unfilled templates were rejected. Two builds from identical sources had the same SHA-256. | `python -B -m unittest discover -s tests -p test_release.py -v` |
| Record logic, 16 tests | Observed the expected outcomes for full and compact workflows, handoff before delivery, choice B, explicit skip with B recommended, automatic and unattended operation, pending answers, missing independent context, unexamined screenshots, missing files, bad references, digest changes and cross-run reuse. A documented problem in the production implementation returned exit 2. Invalid input returned exit 1. | `python -B -m unittest discover -s tests -p test_records.py -v` |
| Blind-evaluation pipeline, 9 tests | A synthetic pilot covered all three conditions and the formal plan had 36 slots. Replayed a seed and separated the key from the judge package. Covered PNG and ZIP metadata, parameter or condition mismatches, missing ratings, recalculating failures at score 1, unknown infrastructure status, ties, exceeded limits, equal weighting per brief, leave-one-brief-out analyses and tracing scores to raw ratings. | `python -B evaluation/test_bench.py` |
| Browser, 51 assertions | Ran a native page and a registered, upgraded Web Component. For the new page, exercised the prototypes and final page, search, empty results, keyboard disclosure and recovery. For the component, reproduced clipping and verified submit, reset, focus and the original wide layout. | `node smoke/replay.mjs` |
| Project discovery and real invocation | Manually extracted the ZIP to `.agents/skills/` in an isolated project. Codex returned the `repo` scope and correct path. A real typed skill invocation elicited the rejection criterion found only in the body of the skill, involving the longest place name, transfer stop and which service it belongs to. | [Host probe](MAINTENANCE.md) |
| Observed runs and separate review | Recorded actual screenshots and states in full and compact records. The full handoff, full delivery and compact delivery each passed validation. A fresh model session without inherited context received only a mobile reader's task and two numerically named screenshots. It found the second Sediment entry and read its identifying clue about the pale band above coarse sand. | [Record format and validation](skills/designfirst/references/records.md) |

On the development machine, `quick_validate.py` from skill-creator also checked the front matter and returned `Skill is valid!` The release verifier supports the project's particular YAML syntax. [Maintenance guide](MAINTENANCE.md)

### Browser observations and rework

- The content page used the same three English entries. In the three-column prototype at 680 × 780, the long middle heading pushed its definition 54 pixels below the neighboring definitions. The rows prototype kept each term and definition aligned. At narrow widths the final page stacked each term with its own content. Filtering initially moved the search field's right edge from x=359 to x=374. After the fix it stayed at x=359 before and after filtering.
- The frozen work-order snapshot overflowed horizontally at 320 pixels. Tab reached the button, but its focus ring was clipped. After the fix the full button and focus indicator were visible at 320 and 360 pixels. Enter submitted once and focus stayed on the button. Desktop actions remained side by side at 1440 pixels.
- The final original smoke run saved 13 PNGs. The fixture observer opened every one. Machine-readable geometry and keyboard results accompanied them. A new replay captures new screenshots, which require a new observer's inspection record. Testing found an Edge launcher that exited early and a simulated Enter that lacked a character event. The replay was rerun after both fixes.
- In a separate forward trial, an implementer without the design history received the original reservation snapshot, repaired it, exercised keyboard reservation and cancellation at 320 and 360 pixels, and inspected four before-and-after screenshots. The trial used a candidate package. The final 0.1.0 package moved the capability check before medium selection and underwent a separate real-host discovery and invocation test. The original exercise page ships with the 0.1.0 maintainer source.

### Limits of the 0.1.0 evidence

Record fixtures tested the decision and evidence rules. No human answered a choice control in this run. The real model invocation used a noninteractive entry point. The separate-context reader review covered screenshots only. Mobile checks simulated CSS viewports in desktop Edge. Physical phones, screen-reader speech, a full WCAG audit and React/Vue execution remained untested.

The formal ratings file contained its header only. The pipeline was tested with synthetic data. The 36 slots describe the experimental design. The real three-condition quality comparison, human ratings and product-quality ranking remained outstanding.

### Rerun the historical release

Use the root of `DesignFirst/` extracted from the [0.1.0 maintainer source](https://github.com/gonggong1234dyendui-crypto/designfirst/releases/download/v0.1.0/designfirst-0.1.0-source.zip). The original local rerun also checked the source allowlist, both ZIP inventories and reproducibility. The formal plan can be generated independently without starting a model or producing study entries.

```text
python -B tools/release.py pack
python -B tools/release.py verify dist/designfirst-0.1.0.zip
python -B -m unittest discover -s tests -v
python -B evaluation/test_bench.py
python -B evaluation/bench.py plan --phase formal --seed 8056331 --out .work/formal-plan
node smoke/replay.mjs
python -B tools/release.py source
```

Select an empty directory for each new plan. Each browser replay creates its own results directory. The public source contains the materials required to reproduce the procedure. Local acceptance screenshots, run records, installed host copies and evaluation keys stay in their own working directories outside the distribution.
