# 一贰 · 文案创作 Skill

## 一句话安装

复制下面这句话发给你的 Agent。

> [https://github.com/yier-lau/yier-script-writing](https://github.com/yier-lau/yier-script-writing) 帮我安装这个仓库里的一贰文案创作 Skill，安装 v1.1.0 正式版。

把想说的话，写成自己愿意开口讲的短视频口播稿。

**v1.1.0** · 作者 **一贰** · [MIT 许可证](LICENSE)

## 能做什么

- **共同创作（默认）**：从已有想法出发，讨论核心表达和观众能得到什么，确认框架，再逐块写作。已确认的原文会保留到整稿。
- **直接起稿**：可以直接拿到一篇完整稿。意图、结构、逐块填充、打磨和理论校验在同一轮内部完成。
- **文案优化**：可以只审稿，只改一句或一段，或授权整体打磨。上传或粘贴一篇完整口播稿，还可以直接看信息单元、口播时间轴、单条密度曲线和逐句建议。

完整稿默认附一条信息密度曲线及少量价值交付节点，帮助判断观众在什么时候听到关键信息。只想拿稿朗读时，可以直接说「只要纯净口播稿」。

## 安装

### 一条命令安装到 Codex

在 macOS 或 Linux 的终端中运行。需要 Git 和访问 GitHub 的网络。该命令安装 GitHub 正式版 `v1.1.0`。

```sh
mkdir -p "$HOME/.agents/skills" && git clone --depth 1 --branch v1.1.0 https://github.com/yier-lau/yier-script-writing.git "$HOME/.agents/skills/yier-script-writing"
```

如果目标目录已有同名 Skill，先在技能列表确认使用的是哪个版本。安装后可以直接说「帮我写口播稿」或「帮我分析这篇口播文案」。要明确指定此 Skill 时，用 `$` 选择 `yier-script-writing`。Codex CLI 可用 `/skills` 检查是否已识别。列表未刷新时可以重启 Codex。[Codex Skills 官方文档](https://learn.chatgpt.com/docs/build-skills)

### 导入其他软件或手动安装

1. 从 [v1.1.0 发布页](https://github.com/yier-lau/yier-script-writing/releases/tag/v1.1.0) 下载 [技能 ZIP](https://github.com/yier-lau/yier-script-writing/releases/download/v1.1.0/yier-script-writing-v1.1.0.zip)。有技能导入功能的软件可以使用该 ZIP。
2. 手动安装时解压 ZIP，将整个 `yier-script-writing` 目录放入宿主应用的技能目录。保留 `SKILL.md`、`references/` 和 `scripts/`。Codex 的用户目录是 `~/.agents/skills/`，当前项目的目录是 `.agents/skills/`。
3. 打开软件，直接提出一个写稿或审稿任务。

写稿和文本分析使用宿主的模型与文件读取能力。生成 SVG 需要宿主能运行 Python 3，脚本只使用标准库。无法运行脚本时，仍可用时间和密度数值交付文本曲线。无需为此 Skill 配置额外 API 密钥、数据库或选题 Skill。

## 快速调用

```text
$yier-script-writing
```

只唤醒时会看到简短引导。已有想法或稿件时可以直接发过来，无需先选模式。

- 「我想讲第一次做饭先练熟一道菜。先跟我讨论这个观点适合怎么讲。」
- 「这个框架可以。先写第一块，写完让我读一下。」
- 「直接写一篇 40 秒口播，只要能念的正文。」
- 「只改第二段最后一句，其他已经确认的内容原样保留。」
- 「帮我看这篇稿最费解的地方，先分析，别改写。」

## 直接分析已有口播稿

上传可读取的稿件或粘贴全文，直接说：

> 帮我分析这篇口播稿。找出每段新增的信息，画一条信息密度曲线，标出重要的交付点，再逐句告诉我哪些值得保留、哪些可以删或合并。只给建议，保留原稿。

已有实际时间戳时一并发送。缺失时间的部分会标明估算依据。完整专项分析直接从原稿开始，已有确认的表达和原文件保持原样。

实测示例包括一篇 16 句的[完整口播稿](examples/analysis/script.md)、[SVG 曲线](examples/analysis/density.svg)及[逐句分析](examples/analysis/report.md)。可在 Skill 目录用同一份数据重画：

```sh
python3 scripts/plot_density.py examples/analysis/density.json /tmp/yier-density.svg
```

## 使用边界

- 工作范围是短视频口播文案，可以给必要的画面表达建议。选题策划、完整分镜、拍摄剪辑、发布及复盘由其他流程处理。
- 案例、经历和结果以你提供或能核实的材料为准。曲线反映对稿件的发布前分析，时长没有实测时会标明估时。播放量和真实留存需从发布后数据获得。
- 方法源于创作实践和案例观察。仓库里的规则可以公开阅读，教学示例为合成素材。原始研究报告、私密对话、原始视频和后台数据未收入。
- 欢迎引导以当前可见对话为准。换到一个没有可用历史的新对话，单独唤醒时可以再次看到引导。

## 版本与验证

v1.1.0 增加已有稿独立分析、逐句建议和 SVG 绘图。更新见 [CHANGELOG.md](CHANGELOG.md)，实测范围见 [v1.1.0 专项验收](tests/results-v1.1.0.md)。首次唤醒等既有能力见 [v1.0.0 验收](tests/results-v1.0.0.md)和[验收清单](tests/acceptance.md)。

Created by 一贰

用 AI 增强能力，而不是替代思考。
