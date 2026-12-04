# DesignFirst 0.1.0

给做前端的 Codex 用的项目级 Agent Skill。在真实内容上试一个会影响判断的布局或交互，把选择落实进项目，再回到原来的状态复查。新页面可以比较两种读序；窄屏按钮只需修复和回归。它不规定品牌色、组件外形或整站起手式。

## 在自己的项目试用

从 [v0.1.0 Release](https://github.com/gonggong1234dyendui-crypto/designfirst/releases/tag/v0.1.0) 下载[项目级安装包](https://github.com/gonggong1234dyendui-crypto/designfirst/releases/download/v0.1.0/designfirst-0.1.0.zip)。维护者可下载[可重建的完整源码](https://github.com/gonggong1234dyendui-crypto/designfirst/releases/download/v0.1.0/designfirst-0.1.0-source.zip)。

1. 打开一个前端项目。在项目根目录创建 `.agents/skills/`。
2. 将 **designfirst-0.1.0.zip** 解压到这个目录。完成后应能打开 `.agents/skills/designfirst/SKILL.md`。ZIP 内已有 `designfirst` 文件夹。使用源码安装时，将 `skills/designfirst/` 整个复制到同一位置。
3. 从该项目目录打开 Codex，新建一个会话。在输入框键入 `$designfirst` 并选择该技能，然后写任务。若新文件未出现在技能列表，请从同一目录重新启动 Codex。[Codex 项目级发现说明](https://developers.openai.com/codex/skills/)

**试一个小改动。** 源码附带可直接打开的[借阅单练习](evaluation/fixtures/reserve/snapshot/index.html)。把它复制为试用项目的 `index.html`，在 Codex 发出这句话：

> $designfirst 只修 index.html 中长预约按钮在 320 像素下的换行和键盘焦点。请保留原文案和预约、撤销行为。在失败宽度和 360 像素各复查一次。

**试一个新页面。** 可以直接提供自己的文字、截图与设计约束。若想用附带材料，将[内容简报](evaluation/fixtures/reader/brief.json)和[原始内容](evaluation/fixtures/reader/copy.json)复制到试用项目，再发出：

> $designfirst 根据 brief.json 和 copy.json 实现阅读页。请用同一份内容做出可打开的草图，再决定怎样组织目录和正文。你定。请留下最终选择的观察依据、打开成品的方法和实际走过的路径。

想参与选择时把“你定”改为“有两种值得比较的读序时，把草图给我看，等我选”。已有 Figma 稿、品牌要求或明确允许的修改范围可直接写进简报。

## 更新与移除

先核对新包的版本和清单，把项目里现有的 `.agents/skills/designfirst/` 移到技能发现目录外作为备份，然后复制新版本的整个文件夹。用新会话试一次后再处理备份。移除时，仅移走该项目的 `.agents/skills/designfirst/`。项目长期规则留在其原有的版本管理文件，本轮证据默认可放 `.designfirst/runs/<id>/`，由项目自行保管。

## 环境与复现

基本使用需要能读项目 Skill 和本地文件的 Agent。核心资料全在包内；可用项目自己的 HTML、Web Components、React、Vue 等入口，沿用各自的预览命令与语义。没有浏览器时可交付本地可打开的原型与人工复查步骤；没有图像输入时区分已截图和已查阅；没有子 Agent 时记录同上下文自检。离线可运行本地工具；宿主模型能否离线工作取决于其部署方式。

校验器和盲测工具使用 Python 3 标准库。本机测试版本及可选浏览器工具见[验收记录](TESTING.md)。没有 Python 时，设计指引、教学片段与手动检查仍可用。仓库测试与打包均在源码根目录执行：

```text
python -B tools/release.py pack
python -B tools/release.py verify dist/designfirst-0.1.0.zip
python -B -m unittest discover -s tests -v
```

[运行交接校验](skills/designfirst/references/records.md) · [四题盲测及评分重放](evaluation/README.md) · [浏览器冒烟与复查](smoke/README.md) · [维护、来源与打包](MAINTENANCE.md)

## 许可证

DesignFirst 采用 [Apache License 2.0](LICENSE)。测试夹具另附[素材说明](evaluation/fixtures/NOTICE.txt)。
