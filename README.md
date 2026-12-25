# 界面设计走查 · UI Design Walkthrough

一款面向 UI/UX 设计师的 [Agent Skill](https://agentskills.io/specification)。用它走查 App 截图、Web 设计稿或可运行的 HTML 原型，把界面问题、修改建议和复查方法整理成一份**可离线打开的交互式 HTML 报告**。

设计、产品和开发可以对着同一张图讨论，按编号记录决定。默认保留原稿。

[下载 ZIP](https://github.com/liesther19940923-lgtm/ui-design-walkthrough/archive/refs/heads/main.zip) · [安装指南](#安装指南) · [调用示例](#调用示例) · [报告与隐私](#报告与隐私)

## 报告里能看到什么

| 评审时想知道什么 | 报告怎么呈现 |
| --- | --- |
| 哪里影响阅读？ | 在原屏上框出标题断行、图文错位、标签拥挤或操作遮挡的位置，点击可看全图。 |
| 改完会怎样？ | 将现状和局部方案并排展示。多套方案可切换比较，建议示意会单独标明。 |
| 操作后发生了什么？ | 对照同一条记录操作前后的画面，例如取消选择后重新打开面板，核对原来的勾选是否保留。 |
| 哪些建议要落实？ | 逐项选择「同意」「试试」「保留原样」「待确认」，补充意见后复制逐条回复或导出 Markdown。复查时沿用原编号。 |

## 安装指南

### 下载 ZIP 安装

1. 点击 **[下载 ZIP](https://github.com/liesther19940923-lgtm/ui-design-walkthrough/archive/refs/heads/main.zip)** 并解压。将包含 `SKILL.md` 的文件夹从 `ui-design-walkthrough-main` 改名为 `ui-design-walkthrough`。
2. 打开要走查的项目，按下表选择对应平台的目录。目录不存在时可以新建。把**整个文件夹**放进去，保留 `assets`、`scripts`、`references` 等子目录。
3. 在该项目里打开新的 Agent 会话，按下方示例调用。如果你使用多个支持同一目录的工具，项目里放一份即可。

| 平台与官方文档 | 项目根目录下的安装位置 | 如何确认或调用 |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `.agents/skills/ui-design-walkthrough/` | 在 CLI 或 IDE 中输入 `$` 选择技能，也可用 `/skills` 查看。 |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/ui-design-walkthrough/` | 输入 `/ui-design-walkthrough`，后面接走查要求。 |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `.agents/skills/ui-design-walkthrough/` | 运行 `/skills reload` 和 `/skills list`，然后在对话中指明技能名。 |
| [Google Antigravity](https://antigravity.google/docs/skills/) | `.agents/skills/ui-design-walkthrough/` | 在当前工作区的对话中指明技能名和需要走查的文件。 |

在 macOS 的访达中，按 `⌘ + Shift + .` 可显示以点开头的隐藏目录。

**检查目录层级**　以 Codex 为例，正确路径是 `.agents/skills/ui-design-walkthrough/SKILL.md`。如果多套了一层 `ui-design-walkthrough-main`，请把里面的内容上移一层。

**希望多个项目都能用？** Codex 和 Gemini CLI 可以把文件夹放在 `~/.agents/skills/`，Claude Code 可以放在 `~/.claude/skills/`。`~` 代表当前用户的主目录。若工具已能找到这个 Skill，无需重复安装。

### 用命令行安装（可选）

已安装 Git 的用户可以从项目根目录运行对应命令，和 ZIP 安装任选一种即可。

**Codex、Gemini CLI、Google Antigravity**

```sh
git clone https://github.com/liesther19940923-lgtm/ui-design-walkthrough.git .agents/skills/ui-design-walkthrough
```

**Claude Code**

```sh
git clone https://github.com/liesther19940923-lgtm/ui-design-walkthrough.git .claude/skills/ui-design-walkthrough
```

如果要把 Skill 文件随团队项目一起提交，建议使用 ZIP 安装，避免在项目中嵌套另一个 Git 仓库。

## 调用示例

先在对话里附上截图或让 Agent 打开项目，把示例中的文件名换成自己的。下面四种走查任务在各平台都可以使用，按上表更换调用方式即可。

### Codex · 整体走查

```text
$ui-design-walkthrough 走查项目中的 index.html，重点看首屏信息层级、卡片一致性和跨页返回。按影响排序，给出原屏证据、修改建议和核对要点，生成离线 HTML，先保留原稿。
```

### Claude Code · 对照同一组件

```text
/ui-design-walkthrough 对照列表页和详情页中的任务卡片，看看字段顺序、状态标签和图文间距哪些可以统一，哪些需要保留差异。把现状和建议方案放在一起供我评审。
```

### Gemini CLI · 验证交互

```text
请使用 ui-design-walkthrough 走查 demo.html 的选择面板。先记录已选数量，取消勾选一项后点取消，再重新打开。对比点确认后的结果，保留操作前后截图。无法实测的步骤标为待验证。
```

### Google Antigravity · 按编号复查

```text
请使用 ui-design-walkthrough，对照上次的走查报告和评审记录.md，复查当前原型的第 2、5、8 条。保留原编号，逐条说明已解决、仍需处理或暂时无法验证的原因。
```

### 其他 AI 或 Agent

支持 [Agent Skills](https://agentskills.io/specification) 的工具可按各自的说明加载完整目录。如果工具不支持安装 Skill，可以把 [SKILL.md](SKILL.md) 和已脱敏的截图作为附件，要求它按其中的方法输出文字走查意见。

**兼容范围**　已在 Codex 中验证报告生成和评审流程。Claude Code、Gemini CLI 和 Google Antigravity 的安装方式依据各自的官方文档整理，尚未逐一实机验证。

## 报告与隐私

- **看图走查**需要模型能读取图片。只提供静态截图时，报告会区分画面可见的问题和需要进一步实测的交互。
- **交互实测**需要可运行的页面，以及 Agent 可用的浏览器操作与截图工具。
- **生成 HTML** 需要文件读写权限和 Python 3。生成器只使用标准库，负责把走查清单和截图打包成单个文件。已有清单可参阅[清单格式与生成方法](references/report.md)。
- **分享前先给原图脱敏。** 报告内嵌完整截图，裁剪和画框仍会保留原图内容。评审意见暂存在当前浏览器中，跨设备交流前请导出 Markdown。
