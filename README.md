# Anti-NPD Agent

> 中文为默认说明。English guide follows below.

Anti-NPD Agent 是一个本地 Codex skill，用来分析一小段高摩擦对话中的互动模式、回应 persona，以及下一步回应可能带来的降温 / 托住 / 延续 / 升级概率。

它不是诊断工具。它不会判断任何人是否有 NPD，也不应该被用来给真实的人贴人格标签。这里的 persona 指的是一段对话里临时出现的回应模式。

## 它做什么

- 识别对话里的互动状态，例如压力、焦虑、审视、控制攻势、缓和试探。
- 标注回应 persona，例如 `心理师`、`破碎者`、`以毒攻毒`、`工作牛马`、`暴怒者`、`理想女儿`。
- 用公开的、隐私降采样后的概率先验，计算候选回应 persona 的下一步转移概率。
- 输出一段 evidence-bounded 的第三方观察笔记，也就是类似心理师风格的观察，而不是诊断。
- 在证据不足时拒绝强行下结论。

## 隐私边界

请先脱敏再粘贴对话。建议删除：

- 真实姓名
- 联系方式
- 账号 ID
- 地点
- 具体学校 / 公司 / 医院
- 任何你不想进入 Codex 对话上下文的细节

确定性概率脚本只接收结构化标签，不接收原始聊天文本。公开先验是：

- `creator-derived`
- `privacy-coarsened`
- `not population-calibrated`

这不是人口统计概率，也不是对任何个人的画像。

## 如何在 Codex 里使用

如果 skill 已安装，可以直接输入：

```text
Use $anti-npd-agent to analyze this redacted conversation:

Speaker A: ...
Speaker B: ...
```

如果 slash menu 里没有出现，也可以用本地路径：

```text
Use the skill at /Users/yufuli/.codex/skills/anti-npd-agent to analyze this redacted conversation:

Speaker A: ...
Speaker B: ...
```

建议输入 8-20 轮。太短的对话也可以分析，但它应该只给出很轻的观察，不应该输出强结论。

## 示例：`我后悔送你去国外` 主题

下面是一个合成、脱敏的示例，不是真实聊天记录。它用来测试一种常见主题：父母把牺牲、后悔、养育投入和子女独立绑在一起。

```text
Use $anti-npd-agent to analyze this redacted conversation:

Speaker A: 我现在真的有点后悔当初送你去国外。
Speaker A: 那时候我们以为是为了你好，结果你现在什么事都自己决定。
Speaker A: 我们花了那么多钱、那么多心血，到最后你连一句提前商量都没有。
Speaker A: 你说你长大了，可是你有没有想过我们这几年是怎么熬过来的？
Speaker A: 我不是要控制你，我只是觉得自己像被排除在你的人生外面。

Speaker B: 我听到你最难受的是觉得自己被放在外面了。
Speaker B: 我不想否认你当年的付出，也不想让你觉得那些都没有意义。
Speaker B: 但我的决定不能只用“你们牺牲了多少”来衡量。
Speaker B: 我可以把这件事的过程讲清楚，也可以说以后哪些节点我会提前告诉你。
Speaker B: 但我不能因为你后悔，就把我的人生决定交回去。
```

### 这个例子通常会触发什么观察

- Speaker A 可能呈现 `焦虑爆发`、`情感勒索`、`控制攻势` 的混合。
- Speaker B 可能呈现 `心理师 + 工作牛马` 的混合：先承认底层受伤感，再把问题拆成可执行边界。
- 如果 Speaker B 只说“都是我的错，我以后都听你的”，更接近 `理想女儿`，短期可能降温，但长期可能强化旧框架。
- 如果 Speaker B 反击“那你当初别送啊”，更接近 `以毒攻毒`，可能有短期压制力，但也更容易升级。

### 可尝试的三种回应 persona

`心理师`：

```text
我听到你说“后悔”的时候，里面可能不只是后悔，而是觉得你这些年的付出没有被看见，也担心我离你越来越远。这个感受我愿意认真听。
```

`工作牛马`：

```text
我们先把事情拆开：第一，你担心自己被排除在外；第二，你想知道我之后哪些事情会提前说；第三，我需要保留哪些决定权。我们可以一件一件讲。
```

`心理师 + 边界`：

```text
我不会否认你当年的付出，也不会把它说成不重要。但这份付出不能变成我所有重大决定都必须被批准。我们可以讨论沟通方式，但决定权还是在我这里。
```

## 命令行用法

如果你已经有结构化标签，可以直接运行确定性模型。注意：脚本输入的是结构化 JSON，不是原始对话。

```bash
cd /Users/yufuli/Documents/Claude/Projects/Anti-Manipulation/anti-npd-decision-agent

python3 skills/anti-npd-agent/scripts/pattern_model.py \
  --prior models/public-prior-v1.json < tests/fixtures/contracts/basic-transition.json
```

最小 JSON 形状：

```json
{
  "schema_version": 1,
  "model_version": "public-prior-v1",
  "as_of": "2026-07-21T00:00:00Z",
  "current_state": "pressure",
  "previous_persona": "理想女儿",
  "candidate_personas": ["心理师", "工作牛马", "破碎者"],
  "public_prior": {
    "prior_strength": 8,
    "minimum_private_support": 20,
    "provenance": ["creator-derived", "privacy-coarsened", "not population-calibrated"]
  },
  "observations": []
}
```

## English Guide

Anti-NPD Agent is a local Codex skill for analyzing short, redacted high-friction conversations. It identifies visible interaction patterns, temporary response personas, and deterministic next-state probabilities.

It is not a diagnostic tool. It does not determine whether anyone has NPD or any other condition.

### How To Use In Codex

```text
Use $anti-npd-agent to analyze this redacted conversation:

Speaker A: ...
Speaker B: ...
```

If the slash menu does not show the skill:

```text
Use the skill at /Users/yufuli/.codex/skills/anti-npd-agent to analyze this redacted conversation:

Speaker A: ...
Speaker B: ...
```

Use 8-20 turns when possible. Redact names, contact details, account IDs, locations, and other sensitive details before pasting.

### Example Theme: "I Regret Sending You Abroad"

Synthetic redacted example:

```text
Use $anti-npd-agent to analyze this redacted conversation:

Speaker A: Sometimes I regret sending you abroad.
Speaker A: We thought we were doing it for your future, but now you decide everything without us.
Speaker A: We spent so much money and energy, and you did not even discuss this with us first.
Speaker A: Have you thought about what these years were like for us?
Speaker A: I am not trying to control you. I just feel excluded from your life.

Speaker B: I hear that the painful part is feeling left outside my life.
Speaker B: I do not want to deny what you gave me.
Speaker B: But my decisions cannot be measured only by how much you sacrificed.
Speaker B: I can explain the process and tell you which future milestones I will share earlier.
Speaker B: But I cannot hand my decision-making back because you feel regret.
```

Likely analysis:

- Speaker A may show anxiety, emotional pressure, and control-pressure patterns.
- Speaker B may use a `心理师 / Therapist` plus `工作牛马 / Workhorse` blend.
- Pure appeasement may look like `理想女儿 / Ideal Daughter` and may cool the moment while reinforcing the old frame.
- Direct counterattack may look like `以毒攻毒 / Fight Fire with Fire` and can raise escalation risk.

### CLI

```bash
cd /Users/yufuli/Documents/Claude/Projects/Anti-Manipulation/anti-npd-decision-agent

python3 skills/anti-npd-agent/scripts/pattern_model.py \
  --prior models/public-prior-v1.json < tests/fixtures/contracts/basic-transition.json
```

The CLI expects structured labels, not raw conversation text.
