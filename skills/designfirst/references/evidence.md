# Capabilities and evidence

A few inexpensive actions on the first critical slice are enough to probe the environment. For each capability, record the successful action or artifact, mark it untried, or record why it is unavailable and what you can use instead. Prefer the project's existing browser and tests. The core workflow can run offline.

| Capability | What supports the claim |
| --- | --- |
| Open a local artifact | Open the actual file or project preview and read a title or state that distinguishes this run. |
| Save a screenshot | Capture the target state from the rendered page and check that the image file is readable. |
| Inspect pixels | Have an observer who can see images open the screenshot. Identify the observer and a relationship in the image that someone else can check. |
| Operate a browser | Enter data in the interface, trigger the action, and return to where you started. Check the endpoint and recovery after an error. |
| Check semantics and keyboard behavior | Read the relevant accessible names and roles. Use keys from a specified starting point, recording focus order, visibility, and where focus returns. |
| Obtain a review in a separate context | Successfully start a session with no inherited history. Send only the task, necessary assets, and artifacts with candidate labels removed. Receive a review. |
| Ask the user | When a choice is needed, try once in ordinary chat or with an available choice control. Record delivery and a reply separately when each occurs. For an unattended entry point, record what establishes that input is unavailable. |

For each piece of visual evidence, record the page or file, CSS viewport, state, observer, and what they actually saw. For interactions, record the device environment, input actions, expected endpoint, and actual endpoint. Prioritize the narrow screen, intermediate size, long label, missing value, or error state most likely to fail. Use the same content, width, and triggering action before and after a fix. On a retry, give the new artifacts new paths, update their references, and preserve the originally selected prototype.

If you can capture a screenshot but have no observer who can inspect its pixels, record “captured, not visually reviewed.” Keep the file and instructions for opening it manually. If you have only DOM or geometry data, report exactly the roles, dimensions, focus, or states measured. If the browser cannot run, deliver an openable prototype, the target width, initial content, actions, and expected outcome. Continue any feasible structure, data, and behavior tests. Device emulation covers only the conditions emulated. A keyboard check or an automated scan supports conclusions about the path it covered. It cannot establish site-wide WCAG conformance.

Self-review can improve the implementation. The value of another review depends on what the reviewer has seen. Identify a “model with no design history,” a “collaborator with inherited history,” a “self-check in the same context,” or a “human review” as appropriate. Keep the author's rationale, candidate labels, and self-scores away from blind reviewers. If a separate session is unavailable, continue with self-review and note its limits. A separate context using the same model still gives a model's opinion. Include prototyping, rework, reviews, and subtasks in the budget.
