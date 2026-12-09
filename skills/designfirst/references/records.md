# Keeping handoff and review records you can reopen

A paragraph and a prototype the recipient can open may be enough for an ordinary handoff. When transferring work between teams, retrying a step, or checking a record from the command line, you can use the bundled [records.py](../scripts/records.py). It reads and writes only the specified run directory and explicitly named attachments, using only the Python 3 standard library. The initial fields are in the [full record](../assets/record-full.json) and [compact record](../assets/record-compact.json) templates.

## Start with material from this run

Run these commands from the root of the project where the skill is installed. Replace `run-01` with a fresh name for this run, and replace the prototype and PNG paths with your actual artifacts. The first command creates the final directory exclusively and exits if it already exists.

```sh
python .agents/skills/designfirst/scripts/records.py init .designfirst/runs/run-01 --mode full
python .agents/skills/designfirst/scripts/records.py attach .designfirst/runs/run-01/record.json scratch/prototype.html
python .agents/skills/designfirst/scripts/records.py attach .designfirst/runs/run-01/record.json scratch/observed.png --name prototype-long-title.png
```

Paste the entire JSON object printed by each `attach` command into the corresponding `prototype` or `screenshot` field. If an artboard has several states, put the steps for reaching the relevant state in `difference` or `state`. An attachment can be self-contained HTML or an image. For a static prototype split across files, include its dependencies, keep the references resolvable, and actually open it once. You can also keep a multi-level resource directory in a working subdirectory of the run and link to it from an attached HTML entry page. The validator checks only the files directly referenced by the record.

When retaking a screenshot, attach it under a new name and explicitly update the reference for the corresponding state. Attachments with an existing name cannot be overwritten. To retry a direction that has already been handed over, create a sibling directory such as `run-02`. Attach this attempt's inputs and screenshots afresh. Each reference includes a random run identifier, a relative path within the run, and a content digest. A stale reference from another run is rejected even when both directories contain identically named files with identical bytes. Assign one writer per run to update `record.json`. Keep lasting design rules accepted by the project under version control. Keep prototypes, screenshots, and local experiments in their respective run directories.

## Fill in the handoff

In full mode, record only facts that affect engineering choices. Give the representative content, the action to complete, the boundary most likely to break the layout, the question under investigation, and the condition that would make you abandon the direction. Each direction in `directions` has an `id` unique to the run, a structural difference, and a `prototype` that can be opened. In `trial`, record the one thing you changed and the conclusion you drew from observation. If you could not see the image, identify the completed check on which you based the provisional decision. Put remaining questions in `handoff.open`.

In `decision`, enter the ID of the recommendation for this run, the reason, the ID of the final choice, and the `signal`. The signal is a short statement of the actual constraint, the user's own words, or evidence about the entry point's capabilities. If you asked in an interactive session and have no answer yet, keep the draft and wait for the reply before handing it over. The checker cross-checks the following values.

| `via` | When it applies | `asked` and `response` | `selected` |
| --- | --- | --- | --- |
| `fixed` | An implementation contract or existing design settles the choice. Make one slice. | `false`, `null` | The only direction |
| `reply` | The user explicitly chooses after seeing the options. | `true`, ID of the direction in the reply | The user's choice |
| `custom` | The user proposes a custom direction and an openable slice has been added for it. | `true`, ID of the new direction | The new direction |
| `skip` | The user explicitly replies “skip” or “you decide.” | `true`, `"skip"` | This run's recommendation |
| `authorized` | The user authorized automatic decisions in advance. | `false`, `null` | This run's recommendation |
| `unattended` | You have confirmed the entry point cannot accept interactive input. | `false`, `null` | This run's recommendation |
| `designer` | The designer made the choice under the task constraints without asking the user to choose. | `false`, `null` | This run's recommendation |

Use `handoff` to describe reading order, key states, changes with viewport size, relationships to preserve, what can vary, acceptance actions, and points left to check. Store the outstanding points in an array. In `environment`, record the browser, operating system, input method or static inspection entry point, and whether tests used device emulation or physical hardware. In this run’s notes, identify the file opened, screenshot capture, whether anyone could see the pixels, actual input, semantic and keyboard checks, the review context, and whether a user reply was received. An observation requires more than downloading an image or seeing a tool's name.

## Record what you actually checked in each key state

A `check` has a `stage` (`prototype` or `implementation`), a specific `state`, and a `viewport` (width and height as two positive integers in CSS pixels). In full mode, include the ID of the `direction` examined. The final record covers both the selected prototype and the implementation. Compare focus, reading order, states, or geometric relationships. Every implementation check should refer to the direction finally selected.

Choose the structure of each check's `visual` field according to the available evidence.

- **Someone actually viewed the screenshot.** Set `status="reviewed"` and `outcome="pass"` or `"issue"`. Include the `screenshot` reference, `observer` (who actually looked), and `observation` (a reproducible finding). Image attachments may be PNG, JPEG, GIF, or WebP. A screenshot should come from the actual rendered view.
- **A screenshot was captured, but nobody inspected its pixels.** Use `status="captured"`, `outcome="unknown"`, the `screenshot` reference, `reason`, and `manual` (how the next person can open and inspect it).
- **No screenshot is available to archive and inspect.** Use `status="unavailable"`, `outcome="unknown"`, `reason`, and `manual`. If you saw the live view, you can say what you observed and why a screenshot could not be retained in the reason.

Record `behavior` separately with `action`, `method`, `outcome`, and `detail`. Use `browser`, `keyboard`, or `human` for the corresponding browser operation, keyboard check, or human trial. In `detail`, describe the change that actually occurred. The outcome can be `pass`, `issue`, or `unknown`. Use `static` if you inspected only source code, the accessibility tree, or unit-level logic. Use `unavailable` when the entry point cannot be used. Both methods require the behavior outcome `unknown`. In `detail`, record what you established and which action still needs to be performed. A narrow viewport emulated on a desktop supports conclusions only about that environment.

For compact mode, create one record for the run with `--mode compact`. Fill in `reproduction`, `change`, `environment`, `checks`, and `review`. Write one `implementation` check at the original failure point and another at a neighboring viewport or state. For a narrow-screen wrapping issue, keep the content, focus, and action the same and vary only the width. Revisit the original failure point after the fix. The final checks refer to the current version. Keep the symptom from before the fix in the reproduction field.

## Review context and command results

Use `review.context` to identify `self` (a self-check in the same context), `inherited-agent` (a collaborator who inherited the history), `fresh-agent` (a separate design context), `human` (human review), or `none`. In `note`, identify the observer and what they observed, or the reason review was unavailable. Use `fresh-agent` only for a genuinely new session that has not been exposed to the design reasoning. Also provide `history="separate"` and an `inputs` array listing what the reviewer actually received from among `brief`, `task`, `assets`, `screenshots`, and `build`. Here `build` means an anonymized interface the reviewer can operate. Inputs containing an author's self-assessment, candidate labels, or rationale do not meet this condition. A human review does not automatically qualify as a blind review.

```sh
python .agents/skills/designfirst/scripts/records.py check .designfirst/runs/run-01/record.json --stage handoff
python .agents/skills/designfirst/scripts/records.py check .designfirst/runs/run-01/record.json
```

The first command is for full mode only. It checks the handoff fields and evidence for the selected prototype. The second also checks the implementation. The `stage` in the JSON output identifies the scope. Exit code 0 covers two results. A `pass` means the recorded checks and references are internally consistent. A `degraded` result itemizes the evidence still missing and why. Exit code 1 with `invalid` indicates an invalid format or reference, or conflicting claims. Exit code 2 with `issues` means the implementation still has observed problems. It may also have evidence limitations. Problems found at the prototype stage inform the design. Explain how they were handled in `trial`.

The script can check attachment digests and the relationships between fields. Actual visual inspection, the authenticity of authorization, judgments of visual quality, and the scope of accessibility findings remain the responsibility of the corresponding observers. Run this command when the project needs it. No host hooks are required.
