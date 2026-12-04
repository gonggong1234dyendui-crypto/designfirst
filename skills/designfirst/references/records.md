# 留下可重开的交接与复查记录

普通交接可以是一段话和一个能打开的原型。要在团队间转交、重试或用命令检查记录时，可用随包的 [records.py](../scripts/records.py)。它只读写指定的运行目录与显式指定的附件，使用 Python 3 标准库。初始字段见[完整记录](../assets/record-full.json)和[精简记录](../assets/record-compact.json)。

## 从本轮材料开始

在安装了本 Skill 的项目根目录执行以下命令。把 `run-01` 换成本轮的新名字，原型和 PNG 路径换成实际产物。第一次命令会独占创建末级目录，已存在就退出。

```sh
python .agents/skills/designfirst/scripts/records.py init .designfirst/runs/run-01 --mode full
python .agents/skills/designfirst/scripts/records.py attach .designfirst/runs/run-01/record.json scratch/prototype.html
python .agents/skills/designfirst/scripts/records.py attach .designfirst/runs/run-01/record.json scratch/observed.png --name prototype-long-title.png
```

把每次 `attach` 打印的整个 JSON 对象粘入对应的 `prototype` 或 `screenshot` 字段。若同一画板有多个状态，在 `difference` 或 `state` 中给出进入相应状态的办法。附件可采用自包含 HTML 或图片。拆分的静态原型应连同它依赖的资源一起提供，保持引用可解析，并实际打开一次。多层资源目录也可以保存在本轮的工作子目录，用一个附上的 HTML 入口链接过去。校验器只核验记录里直接引用的文件。

重拍一张图时，用新文件名附上，再明确更新对应状态的引用。同名附件无法覆盖。已经交接的方向需要重试时，在旁边新建 `run-02`，用本次输入和本次截图重新附档。各轮的引用包含随机轮次标识、包内相对路径与内容摘要，两个目录里同名同内容的旧引用也会被拒绝。每轮指定一人更新 `record.json`。用版本管理保存经过项目认可的长期设计规则，本轮原型、截图和局部试验留在各自目录内。

## 交接时怎样填写

完整模式只记录对工程选择有影响的事实。给出代表内容、要完成的动作、最可能使布局失效的边界，以及正在验证的疑问和放弃条件。每个 `direction` 具有在本轮唯一的 `id`、结构差异与可打开的 `prototype`。用 `trial` 留下改变的一件事与实际观察后的结论。无法看图时，注明根据哪种已完成的检查作出暂定判断，剩余问题记到 `handoff.open`。

在 `decision` 填入本轮的推荐标识、推荐理由、最终选中标识与 `signal`。后者是一句实际约束、用户原话或运行入口能力依据。交互问过且尚未收到选择时，保留草稿，等回信再交接。程序使用以下值对照核验。

| `via` | 适用情形 | `asked` 与 `response` | `selected` |
| --- | --- | --- | --- |
| `fixed` | 实现契约或现有稿已解决分歧，只做一个切片 | `false`，`null` | 唯一方向 |
| `reply` | 展示方案后收到明确选项 | `true`，回复对应的方向标识 | 回复的方向 |
| `custom` | 用户给出自定义方向，已补入可打开的切片 | `true`，新方向标识 | 新方向 |
| `skip` | 用户明确回复跳过或由你决定 | `true`，`"skip"` | 本轮推荐 |
| `authorized` | 用户事先授权自动决定 | `false`，`null` | 本轮推荐 |
| `unattended` | 已确认此入口无法接收交互输入 | `false`，`null` | 本轮推荐 |
| `designer` | 设计者未发起选择，按任务约束直接定向 | `false`，`null` | 本轮推荐 |

`handoff` 描述读序、关键状态、尺寸变化、需保住的关系、可调整处、验收动作与待查点，待查点用数组。用 `environment` 记录浏览器、系统、输入方式或静态检查入口，以及模拟设备与实机的区别。把当前会话的能力试用留在本轮笔记，包括试开的文件、截图、能否看到像素、实际输入、语义与键盘检查、评审上下文和接收用户回答的结果。下载了一张图或拿到了工具名都不足以填写观察。

## 每个关键状态实际检验了什么

一项 `check` 使用 `stage`（`prototype` 或 `implementation`）、明确的 `state` 与 `viewport`（宽、高两个正整数，单位为 CSS 像素）。完整模式还需填写本次所看 `direction` 标识。最终记录包括选中原型与正式实现两处，对照焦点、读序、状态或几何关系。正式实现各项应指向最终选定的方向。

每项的 `visual` 根据事实选一种结构。

- 已实际查看截图。填 `status="reviewed"`、`outcome="pass"` 或 `"issue"`、`screenshot` 引用、`observer`（实际查看者）和 `observation`（可重现的发现）。图片附件支持 PNG、JPEG、GIF 或 WebP。截图应来自真实画面。
- 已截图但没有看到像素。填 `status="captured"`、`outcome="unknown"`、`screenshot` 引用、`reason` 与 `manual`（下一位怎样打开并查看）。
- 没有可归档并查看的截图。填 `status="unavailable"`、`outcome="unknown"`、`reason` 和 `manual`。如果看到了实时画面，可在原因中写明所见和无法留存截图的限制。

`behavior` 单独记录 `action`、`method`、`outcome`、`detail`。浏览器操作、键盘与人工试用分别用 `browser`、`keyboard` 或 `human`。在 `detail` 写出实际变化。操作结论可为 `pass`、`issue` 或 `unknown`。只查了源码、语义树或单元逻辑时用 `static`，入口不可用时用 `unavailable`。这两种的行为结论填 `unknown`，在 `detail` 留下查到了什么、还要怎样实际操作。桌面模拟窄视口只能支持该环境下的结论。

精简模式用 `--mode compact` 创建同一轮的一条记录，填入 `reproduction`、`change`、`environment`、`checks` 与 `review`。给原失败点和相邻视口或状态各写一个 `implementation` 检查。窄屏换行问题应保持内容、焦点和动作一致，只变宽度。完成修正后重看原失败点，最终检查指向当前版本，把修正前现象留在复现字段。

## 评审与命令结果

`review.context` 可为 `self`（同上下文自检）、`inherited-agent`（继承历史）、`fresh-agent`（独立设计上下文）、`human`（人工复核）或 `none`。在 `note` 说明观察者、观察或不可用原因。只有真实新会话、未暴露设计推理时才填 `fresh-agent`，额外填 `history="separate"` 和 `inputs` 数组，列出实际收到的 `brief`、`task`、`assets`、`screenshots` 或 `build`。其中 `build` 指可操作的匿名界面。带作者自评、候选标签或理由的输入不符合这一条件。人工复核不自动具备盲评资格。

```sh
python .agents/skills/designfirst/scripts/records.py check .designfirst/runs/run-01/record.json --stage handoff
python .agents/skills/designfirst/scripts/records.py check .designfirst/runs/run-01/record.json
```

第一条仅用于完整模式，检查交接字段与选中原型的证据。第二条也检查实现。JSON 输出的 `stage` 标明范围。退出码 0 包含两种结果。`pass` 表示所填检查和引用自洽，`degraded` 会逐项给出仍缺少的证据及原因。退出码 1 的 `invalid` 指格式、引用或声明矛盾。退出码 2 的 `issues` 指正式实现还留有被实际观察到的问题，可以同时带有证据限制。原型阶段发现的问题是设计输入，应在 `trial` 说明如何处置。

脚本可以核验附件摘要与字段间的关系，实际看图、授权的真实性、视觉品味和无障碍范围仍需由相应观察者负责。这个入口由项目按需执行，无需配置宿主 hooks。
