# DesignFirst 0.1.1

DesignFirst is a project-scoped Agent Skill for Codex frontend work. Try a consequential layout or interaction with real product content, carry the decision into the implementation, then revisit the state that tested it. A new page may warrant comparing two reading orders. A narrow-screen button may need only a local fix and a regression check. DesignFirst leaves brand colors, component shapes and overall composition to each project.

## Install in a project

Download the installer for use in a project. The maintainer source includes the practice pages, tests and build tools. To build the installer yourself, run `python -B tools/release.py pack` from the source root. It writes `dist/designfirst-0.1.1.zip`. [Skill installer](https://github.com/gonggong1234dyendui-crypto/designfirst/releases/download/v0.1.1/designfirst-0.1.1.zip) · [Complete maintainer source](https://github.com/gonggong1234dyendui-crypto/designfirst/releases/download/v0.1.1/designfirst-0.1.1-source.zip) · [v0.1.1 release](https://github.com/gonggong1234dyendui-crypto/designfirst/releases/tag/v0.1.1)

1. Open the frontend project. Create `.agents/skills/` in its root.
2. Extract the installer into that directory. The ZIP already includes the `designfirst` folder. Check that `.agents/skills/designfirst/SKILL.md` exists. When installing from source, copy the entire `skills/designfirst/` directory to the same location.
3. Open Codex from the project directory and start a new conversation. Type `$designfirst`, select the skill, then describe the task. If the skill does not appear, restart Codex from the same directory. [Codex project skill discovery](https://developers.openai.com/codex/skills/)

Describe the task in your preferred language, including Chinese or English. DesignFirst works in the user's language. Its English entry points to four references for the steps that need them. [Skill instructions](skills/designfirst/SKILL.md)

### Try a local fix

Copy the [reservation exercise](evaluation/fixtures/reserve/snapshot/index.html) to the trial project as `index.html`. Try this request.

> $designfirst Fix only the long reservation button in index.html. At a width of 320 CSS pixels its label must wrap and its keyboard focus must remain visible. Preserve the existing copy and the reserve and cancel actions. Recheck at the failing width and at 360 pixels.

### Try a new page

Supply your own copy, screenshots and design constraints, or copy the [reading-page brief](evaluation/fixtures/reader/brief.json) and [source content](evaluation/fixtures/reader/copy.json) into the trial project. Try this request.

> $designfirst Build the reading page described in brief.json and copy.json. Use the same content to sketch a layout I can open before deciding how to organize the table of contents and article. You decide. Leave the observation behind the final choice, how to open the result, and the path you actually exercised.

To participate in that decision, replace “You decide” with “If there are two reading orders worth comparing, show me the sketches and wait for my choice.” Include any existing Figma design, brand requirements or limits on what may change in the brief.

## Update, restore or remove

Check the new version and manifest. Move the project's existing `.agents/skills/designfirst/` to a backup **outside the skill-discovery directories**, then copy in the whole new folder. Try it from a fresh conversation before retiring the backup. To restore the previous version, move the new folder out of discovery and put the backup in its original location. The published Chinese-first version can also be restored from the [v0.1.0 release](https://github.com/gonggong1234dyendui-crypto/designfirst/releases/tag/v0.1.0), [installer](https://github.com/gonggong1234dyendui-crypto/designfirst/releases/download/v0.1.0/designfirst-0.1.0.zip) or [reproducible maintainer source](https://github.com/gonggong1234dyendui-crypto/designfirst/releases/download/v0.1.0/designfirst-0.1.0-source.zip).

To remove the skill, move only this project's `.agents/skills/designfirst/` out of discovery. Keep long-lived product rules in their existing version-controlled files. The project owns the evidence for each run, which can live in `.designfirst/runs/<id>/`.

## Requirements and reproduction

Basic use requires an agent that can read project skills and local files. The package contains its core guidance. Use the project's own HTML, Web Components, React, Vue or other entry points, preview commands and semantics. Without a browser, you can deliver a locally viewable prototype and manual checks. Without image input, distinguish capturing a screenshot from examining its pixels. Without a subagent, record a same-context self-review. Local tools work offline. Offline inference depends on the host model's deployment.

The record validator and blind-evaluation tools use the Python standard library. The evaluation suite requires Python 3.10 or later. Without Python you can still use the design instructions, teaching examples and manual checks. Run the commands below from the maintainer source root. Tested versions and optional browser tools are listed in the [verification record](TESTING.md).

```text
python -B tools/release.py pack
python -B tools/release.py verify dist/designfirst-0.1.1.zip
python -B -m unittest discover -s tests -v
```

[Validate a handoff](skills/designfirst/references/records.md) · [Four-brief blind evaluation and score replay](evaluation/README.md) · [Browser smoke tests and manual checks](smoke/README.md) · [Maintenance, provenance and packaging](MAINTENANCE.md) · [Version history](CHANGELOG.md)

[Preservation audit and verification evidence](AUDIT.md) · [Release notes](RELEASE-NOTES.md)

## License

DesignFirst is distributed under the [Apache License 2.0](LICENSE). The evaluation fixtures carry a separate reuse grant. [Fixture notice](evaluation/fixtures/NOTICE.txt)
