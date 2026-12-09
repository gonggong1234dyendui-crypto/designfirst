# Two offline fixtures you can open directly

The English field-guide entries, work order, markup, code and styles are original test materials. The full workflow starts with field-guide entries of different lengths. The compact workflow starts with a clipped focus indicator on an existing work order. These fixtures ship with the maintainer source so the checks can be reproduced. The skill installer contains the guidance and tools used on an actual project.

## Try the paths manually

1. Open `notes/study.html` in a browser. Append `?layout=spread` and then `?layout=rows` to the address. Keep the same three entries. Narrow the viewport from 1440 to 680 CSS pixels and compare the relationship between the long term and its definition.
2. Open `notes/index.html` at 390 × 844. Press Tab to reach the search field, enter `SEDIMENT`, then press Tab twice to reach `Field mark`. Enter opens a field observation beginning “A smooth, pale band”. Press Enter again to close it and retain the search term. Return to the search field and append `xyz` to reach the empty state. Click `Clear` to restore the three entries and return focus to the field. At 320 pixels wide, inspect text reflow and check for horizontal page scrolling.
3. At 320 × 700, open `transfer/index.html`. Tab to the long button and inspect its right edge and focus ring. Open `transfer/fixed.html` at the same viewport and try it again. Submitting should show `Transfer confirmed.` Tab to `Reset` and press Enter to clear the status. Repeat at widths of 360, 390 and 1440 pixels. The repair retains the same `work-order.js` and base styles and adds the local `repair.css`.

## Replay in a browser

Run from the maintainer source root. The replay uses the WebSocket client built into Node 22.4+ and an already-installed version of Edge, Chromium or Chrome that supports CDP. See the [verification record](../TESTING.md) for the tested configuration. Manual checks need only a browser.

```sh
node smoke/replay.mjs
```

Use `--study` to exercise just the two prototypes and the component baseline. Use `--browser "absolute path to browser executable"` to select an installed browser, or `--out "evidence parent directory"` to choose an output parent. Each run creates its own `run-*` directory in that parent. The launcher uses a fresh browser profile, `file://` pages and an OS-assigned loopback debugging port. It closes the browser it launched. The default output parent is `local-evidence/smoke/`. The browser and record tools can operate offline.

`results.json` records the input methods exercised, CSS viewports, measurements, completed assertions, failure location and screenshot names. A browser startup error or failed assertion exits nonzero. If an appropriate browser is unavailable, use the manual steps on an available device and record which actions were possible. Replay captures pixels. An observer must open the PNGs and separately record what they saw. The two tested entries are a native page and an upgraded Web Component running in a real browser. Physical mobile input, screen-reader speech, other browser engines and third-party frameworks require their own environments.
