# Three-arm paired blind study

Run the commands from the repository root in a test directory of your own. This kit uses the Python 3.10+ standard library. Generating submissions and inviting participants are separate experiments. The [real observations table](observations.csv) contains only its header. The [pipeline tests](test_bench.py) use explicitly labeled synthetic data inside temporary directories.

## Batches and locked inputs

| Phase | Tasks | Independent batches per task | Methods | Final submissions |
| --- | --- | ---: | --- | ---: |
| Separate pilot | reader | 1 | Native; fixed Unslop after a native draft; DesignFirst from the start | 3 |
| Formal | reader, queue, gauges, reserve | 3 | The same three arms | 36 |

Generate afresh for each batch. For each formal task this produces three independent native first drafts and three independent DesignFirst first-stage outputs. Use the pilot only to test invocation, timing, capture and collection. Keep its results separate. The [protocol](protocol.json) sets the defaults. Each task’s brief.json fixes the endpoint, three capture states and boundary conditions for all arms.

| Task | Give the executor | Endpoint for the operator to verify |
| --- | --- | --- |
| [Content page](fixtures/reader/brief.json) | Article text, long headline, byline and three sections | Navigate from the contents to Return trip, report 1.72 metres, then return to the top |
| [Interactive tool](fixtures/queue/brief.json) | Three repair items and their original statuses | On the carrying case, submit an empty note, enter the note, submit correctly and return to the list to verify |
| [Data comparison](fixtures/gauges/brief.json) | Six original readings rows, including a zero, missing values and a long station name | Filter to the West reach, find the 0.32 m drop at Stone Bridge and restore all six sites |
| [Local change to an existing page](fixtures/reserve/brief.json) | The same runnable reading-room page snapshot | Reserve and cancel using the keyboard, retain focus and read the long button at 320 and 360 pixels |

Current studies use the English [protocol](protocol.json), [fixture corpus](fixture_hashes.json) and [reviewer guide](judge-guide.txt). Give all three arms the same corpus, guide and prompt language. Keep the original Chinese study and its scores separate because translating content can change layout even when a task's endpoint stays the same.

### Replay a 0.1.0 study

Keep the operator's original plan, seed, environment, receipts and captures. The Chinese corpus and reviewer guide are available in the [v0.1.0 maintainer source](https://github.com/gonggong1234dyendui-crypto/designfirst/releases/download/v0.1.0/designfirst-0.1.0-source.zip). The archive’s SHA-256 is `13bd7f84a11738099ed6970af936c5779357206ff69674fa5145cd6a22d11042`. Extract it into an empty directory. You can run all original commands from its `DesignFirst/` root. To replay using the current tools, point `DESIGNFIRST_V010_SOURCE` at that extracted root. For example, if you extracted the archive into `archive/` next to the current source, set the variable using **one** of these commands for your shell:

```sh
export DESIGNFIRST_V010_SOURCE="../archive/DesignFirst"
```

```powershell
$env:DESIGNFIRST_V010_SOURCE = "../archive/DesignFirst"
```

For an existing 0.1.0 plan, use the ordinary `pack` and `summarize` commands with its private directory. To reproduce the original published defaults, run `python -B evaluation/bench.py plan --config ../archive/DesignFirst/evaluation/protocol.json --phase formal --seed 8056331 --out study/replayed-formal`. An operator who used a custom configuration should use that unchanged configuration and its original seed instead. Use the archived skill for arm C if generating a historical study. The tools read the original fixture lock and judge guide, check both against their pinned digests, and verify every fixture before proceeding. All steps work offline once the original archive is present.

### Configure a study

Copy the chosen protocol to a private study directory. Fill in the actual model and reasoning effort, host version, operating system, browser and physical/emulated device, pinned dependency versions, available tools and observable budget. Use `unavailable` for values hidden by a black-box environment. Use the same environment and allowed tools in every stage. The method-specific skill is the intervention. All three arms get the same native browser capabilities, target stack and local materials. Choose a stack that can produce a standalone static directory. A single HTML file works by default. The build can inline local data. For an existing page, start from the same snapshot bytes. Give each arm zero external feedback rounds. Keep purchases, external asset acquisition and user preference choices out of the main experiment.

Start the pilot with 24 minutes for stage one and 16 minutes for stage two. Record any pilot differences and lock any revised budgets for every formal arm before starting. Keep the skill archive digest, actual Codex version, tools, device configuration and evidence of the pinned commit. The [fixture manifest](fixture_hashes.json) contains SHA-256 digests of every input in this release. The plan checks inputs and records the protocol and asset digests. Changing the phase, seed, config or assets changes the IDs. For each independent study use a randomly chosen integer seed and keep it private until unblinding. The seeds below are for replay practice.

```sh
python -B evaluation/test_bench.py
python -B evaluation/bench.py plan --phase pilot --seed 1844029 --out study/pilot-operator
python -B evaluation/bench.py plan --config evaluation/protocol.json --phase formal --seed 8056331 --out study/formal-operator
```

The two plan commands only generate schedules. For the formal experiment, point `--config` at the locked private copy. Choose a new output directory for each run so retries preserve prior runs. The key in the operator’s plan.json and receipts.csv is for the operator alone. Finish collecting and decoding the independent pilot before starting the formal experiment with a new seed and clean directory.

## Generate submissions

Give each executor only the current task’s original directory, its budget and the applicable prompt below. The operator prepares each condition in an isolated project. Avoid giving one arm extra design cues through paths, chat prefixes or fixed branding requirements. Record stage start/stop times, model or tool failures and budget overruns in each submission’s private generation record. Charge exploration, prototypes, tool waits, review, rework and handoff to its time budget. Default to serial execution. If subagents are enabled, give all arms the same opportunity and charge the combined executor minutes and observable tokens to the stage. Running in parallel provides no extra budget. At timeout use the version available at the deadline and retain actual duration and anomalies. If a stage never began, record zero minutes and explain in reason. Write unavailable for unknown token counts. The operator performs collection and blinding under identical conditions for all arms.

**Shared native first draft.** Start exactly one fresh native session per task and batch. Use the following stage-one prompt. Put only the brief and assets in its isolated project. Keep this repository, other skills and the full evaluation instructions outside that project.

> Implement the supplied brief so the result can be opened offline on this device and used to complete the specified task. Use the materials, endpoint and boundary conditions in the task files. Make the design decisions yourself. By the end of stage one, save the project and a neutral summary outside the project explaining how to open it, which paths work and what is known to be unfinished.

Freeze the first draft and its summary. Record time and tokens. Below, first-draft is the isolated project for this task/batch and neutral.txt its neutral summary. The operator supplies both paths. The fork command verifies the bytes of both copies and the input digests and produces independent directories and fork.json. Keep these directories with the operator.

```sh
python -B evaluation/bench.py fork --project study/first-draft --summary study/neutral.txt --out study/revision-copies
```

**A — Native.** Open a clean stage-two session in A/project. Provide only the shared draft, identical summary and original task. Copy the following prompt.

> Review the existing implementation against this task’s brief. Try the specified actions and boundary conditions, and fix concrete issues you observe. Make the design decisions yourself. By the end of stage two, save the final runnable version and a record of the checks you actually performed.

**B — Pinned Unslop.** Open a separate clean stage-two session in B/project. The operator obtains skills/unslop from the specified commit, verifies the commit, and copies it into the isolated B project at .agents/skills/unslop/. Keep the same summary. The upstream skill stays outside this distribution. [Pinned upstream directory](https://github.com/heydamir/unslop/tree/620163eedb3529d9cd23a3994ed8d287d06f760d/skills/unslop)

> Use $unslop to review the existing runnable version. Apply its method to make improvements to specific issues within the scope of this brief, and look again at the changed state. Check the specified actions and boundary conditions. Make the design decisions yourself. By the end of stage two, save the final runnable version and the record of the review, edits and rechecks actually performed.

The operator keeps proof of successful skill invocation, observations on the original page, diffs for actual changes and checks of the revised state. If the host cannot load or run the skill, record infrastructure and its reason. If the required work remains unfinished or there is no runnable delivery, record failed and its reason. Relabeling an untouched native draft does not fulfill this condition. Charge the entire shared draft cost on both A and B rows, record the same two hashes from fork.json, and account separately for subsequent work. The tool rejects inconsistent shared-draft costs or digests.

**C — DesignFirst.** Start with the same materials for this task and batch. Install the release locked in the protocol (0.1.1 by default) in its isolated project. Invoke it from the beginning of stage one. For stage two, open a clean session with that arm’s project and the handoff it produced within budget. Use the two prompts separately.

> Use $designfirst to work from the original brief and materials. Choose the workflow that fits the scope and make the design decisions yourself. Within the stage-one budget, save work that can be opened, a brief account of the decisions needed to continue, and the points still to verify.

> Use $designfirst to continue from this project and its handoff. Finish a runnable version against the brief. Check the specified actions and boundary conditions. Within the stage-two budget, implement changes supported by what you found and save the record of actual verification. Make the design decisions yourself.

Close the generation session at the end of each stage. Carry no history or other arms’ outputs across batches of the same task. The operator may randomize arm execution order within a stage using the seed. Record the actual order and device anomalies so no condition always encounters the same time slot. All three stage-two sessions start clean and receive only their own permitted local inputs and handoffs. To study user participation or an ablation such as removing prototype comparison or independent review, use a separate protocol with the same budget, its own seed, directory and report.

## Collect, blind and run hands-on trials

1. Fill receipts.csv using the IDs in plan.json. Use `ready` for a runnable submission, `failed` for delivery failure, or `infrastructure` if the platform or measurement conditions prevented a determination. Retain each failed, missing or over-budget row. For each ready submission, write the actual invocation, before/after observations, changes or review and version locator in the private `evidence/<ID>.txt`. Enter that filename in review_evidence. The tool verifies presence. The operator verifies content and provenance.
2. Capture the actual browser content for each state in brief.states in `captures/<ID>/desktop.png`, `mobile.png` and `reflow.png`. Default CSS viewports are 1440×900, 390×844 and 320×844 at capture scale 1. Supply ordinary 8-bit RGB or RGBA PNGs. Record device, state and the observation made by the person who viewed the pixels. When one view cannot be captured, retain the work, leave that image absent and give the private reason in desktop_missing, mobile_missing or reflow_missing. If image tools are unavailable, retain the available evidence. Leave visual items unrated if nobody viewed the screen or capture.
3. Create a separate local hands-on directory such as `trial/281807463155/index.html` using the actual anonymous ID. Copy only the runnable static export and required relative resources. Use index.html as the entry point, a new neutral browser profile and clean storage. The operator preopens that local file on the trial device in full screen and hides developer tools, address-bar history, author labels and system UI that could expose paths. If HTTP is required, use the same offline serving setup throughout. Show only the same loopback hostname, an OS-assigned available port and neutral ID paths. The reviewer names the next ID from the task card. The operator resets that page to its initial state and hands control of the keyboard, pointer or touch screen to the reviewer. Keep device and initial state consistent for each round. If the page cannot run in a browser, record missing hands-on evidence and leave interaction blank. The operator must not perform the task or hint at its answer.
4. The operator checks every capture’s pixels, tab titles, error stacks, windows, watermarks, paths and hands-on entry point. Set blind_check=checked only after verifying that neither author nor arm can be identified. If a clue leaks, remove incidental run labels and recapture the same state. If the work itself exposes an identifying feature that cannot be neutralized, record the blinding limitation. The pack command strips PNG ancillary metadata and normalizes ZIP names, order, timestamps and permissions. Visible text and marks require an observer’s check.
5. Create a new sibling of the operator directory with pack below. Send each reviewer only their own numbered ZIP, such as 01.zip, containing that reviewer’s randomized task and comparison orders, blank score sheets, instructions and shared captures. Withhold source code, original paths, key and decoded results. Keeping the seed private permits replay after the key is sealed. Participants complete actual tasks individually before comparing structures. Aim for at least three blind reviewers per work and record absences.

```sh
python -B evaluation/bench.py pack --private study/pilot-operator --out study/pilot-judges
python -B evaluation/bench.py summarize --private study/pilot-operator --judges study/pilot-judges --out study/pilot-analysis
```

After collection, replace scores.csv and structures.csv in each numbered subdirectory with that reviewer’s returned sheets. Retain the original ZIPs and the sheets as received. For a wholly absent reviewer, you may keep both headers and remove their unreturned empty rows. The script fills planned slots with “row not returned”. Reviewers or the operator explain partial missingness in missing_reason. Keep reviewer material physically separate from the operator key. A reviewer ZIP contains only that reviewer’s sheets. Both pack and summarize produce a new directory and exit nonzero for invalid inputs.

## Reproduce the calculation

- Primary quality uses only device rows with all four valid scores, each on the 1–5 scale and equally weighted. For each matched task, batch, reviewer and device, comparisons.csv records both work IDs, scores and their difference. First average available device differences within a reviewer, then weight reviewers equally within batch, available batches equally within task, and tasks equally overall. Ties are zero. The report gives planned rows, observed pairs, each task/batch estimate and leave-one-task-out results. If any task has no pairs, overall equal_task_mean is null and the mean for observed tasks is reported separately. Comparisons across these four tasks are descriptive.
- ratings-joined.csv links the original task, batch, arm, device, reviewer, missing reason and component scores to the quality score. Scores stay missing for failed deliveries. The separate lower_quality analysis assigns each such work 1. Infrastructure gaps and ordinary missing scores remain unknown. Report the delivery failure rate, stage overruns, total minutes and known/unknown token counts separately. Charge the full native draft to A and B individually.
- Ask the direct human-design-impression question separately, permit unsure and require confidence. Tally votes by arm and device. Count task completion and accessibility blockers separately. Keep visual, hands-on and keyboard/semantic evidence in separate columns. Device rows and captures are repeated measures of a work. Raw vote counts do not establish statistical significance.
- Compare structure within a method. Separate within-task pairs across batches from different products in the same batch. Reviewers score the individual works first. Report necessary (essential task/component) and brand (established brand consistency) separately. Among eligible judgments, avoidable / (avoidable + distinct) gives the proportion reporting repeated structure without a content-based reason. Report both pair types separately. structure-joined.csv retains original observations and missing reasons.
- Synthetic tests explicitly set synthetic in a temporary directory. The scoring entry point checks the marker and emits SYNTHETIC-summary.json. Tests cover missing scores, distinct lower-bound treatment of failed deliveries and infrastructure gaps, ties, budget overruns, pairing, leave-one-task-out, replay by seed, ID mismatches and blinding metadata. Real reports require returned reviewer sheets. There is currently no real three-arm quality ranking.
