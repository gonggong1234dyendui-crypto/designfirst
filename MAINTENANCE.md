# 维护 DesignFirst

## 0.1.0 · 2026-12-04

初版提供完整设计流程、局部修复流程、三个不同起点的教学案例、交接校验器与空白模板。维护工具另含两个本地浏览器入口、四题三组盲评、固定素材摘要和合成数据回放。项目级安装只分发 `skills/designfirst/` 中列入清单的文件。运行痕迹、试验截图、评委映射及本机文件不随 Skill 发布。

## 打包和复查

只编辑 `skills/designfirst/` 这份分发源。修改入口或引用时，在 `tools/release.py` 核对 Skill 文件白名单；维护者源包的附加文件从 `tools/source-files.txt` 逐条选取。两个清单都采用显式文件名。若改版本，同步入口 metadata、打包器、文档、宿主探测客户端及评测锁，重新制作摘要。测试本身不能证明设计品味。

```text
python -B tools/release.py pack
python -B tools/release.py verify dist/designfirst-0.1.0.zip
python -B -m unittest discover -s tests -v
python -B tools/release.py source
```

将源码 ZIP 解压到一个空目录，进入解压出的 `DesignFirst/`，重跑上述命令、[评测测试](evaluation/README.md)和可选的[浏览器冒烟](smoke/README.md)。核对两次相同输入生成的 ZIP 的 SHA-256。ZIP 条目按名排序，固定时间、权限和储存方式；源码保持 UTF-8 和原始字节。校验器核对本版本自行使用的固定 YAML 子集、文件名、标识、版本与 Markdown 相对引用。包内容变化会改变摘要；与可信发布者提供的摘要核对才可验证精确字节。

可选的宿主验证另需 Codex CLI。把发行 ZIP 解压到试用项目的 `.agents/skills/` 后，在源码根目录执行下列命令，并以该试用项目的实际路径代替示例路径。第一条调用真实的技能发现；第二条向当前配置的模型发出一次明确调用，会使用一次会话预算。

```text
python -X utf8 -B tools/host_probe.py "path/to/trial-project"
python -X utf8 -B tools/host_probe.py "path/to/trial-project" --invoke
```

工具启动自己的 stdio 子进程，按路径匹配发现结果，再用宿主的 skill 类型输入调用它。这个可选探测适配本次已核对的 Codex App Server 协议。CLI 若有变化，先查 `codex app-server --help` 与本机生成的协议，或在试用项目的新会话里选择 `$designfirst` 手动验证。一次显式调用只证明该次加载情况。

## 规范和比较材料

以下资料于 2026-12-04 查阅。运行时不下载它们。官方 Codex 链接在查阅时跳转到 ChatGPT Learn 对应页面。

- Agent Skills 定义了带 front matter 的 `SKILL.md`、名称与目录名的关系、字符串 metadata 以及渐进读取资源的约定。[Agent Skills 规范](https://agentskills.io/specification)
- Codex 记录了项目 `.agents/skills/` 的发现范围、显式调用和可选展示元数据。此包直接以目录分发。[Codex Skills](https://developers.openai.com/codex/skills/)
- 子 Agent 和内置浏览器的可用性受入口与环境影响。本项目对上下文来源、实际操作和像素查阅分别取证。Hooks 属于单独配置的宿主功能，本项目用显式校验命令。[Subagents](https://developers.openai.com/codex/subagents/) · [Browser](https://developers.openai.com/codex/app/browser/) · [Hooks](https://developers.openai.com/codex/hooks/)
- Damir Sokolovsky 的 Unslop 从既有界面审查、选择方向进入分项修改。B 组锁定提交 `620163eedb3529d9cd23a3994ed8d287d06f760d`，项目级入口是该提交的 `skills/unslop/`。上游 README 标示 CC BY 4.0。准备真实实验时独立取得此版本，保留上游署名与许可。[固定版本](https://github.com/heydamir/unslop/tree/620163eedb3529d9cd23a3994ed8d287d06f760d)
- 比较阅读了 Anthropic 的 frontend-design 对主题、排版与简报的处理，以及 Paul Bakaus 的 Impeccable 对已有界面的定向审查。两者仅作背景阅读；正式三组的干预保持预注册版本。[Anthropic frontend-design](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md) · [Impeccable](https://github.com/pbakaus/impeccable)

## 权属与发布状态

核心指令、脚本、模板、教学文本和冒烟素材为本项目独立编写。测试使用原创虚构数据和本机系统字体。盲测夹具的复用范围见[素材说明](evaluation/fixtures/NOTICE.txt)。外部参考的指令、代码、字体、图像及品牌素材均未收入分发。

本项目的原创代码、指令、文档和测试素材按 Apache License 2.0 分发。仓库根目录与 Skill 安装包各附一份完整的[许可证](LICENSE)。评测夹具原有的独立复用授权继续有效，分发时保留其素材说明。版本标签为 `v0.1.0`。[GitHub Release](https://github.com/gonggong1234dyendui-crypto/designfirst/releases/tag/v0.1.0)
