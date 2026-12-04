---
name: multi_model_team_orchestrator
description: Organize a configurable multi-model team collaboration within a single session, using "role cards". Each role card declares that role's responsibility, input, output format and model-routing preference; the default set is four cards (host, write-code, test, review), and you can add or remove any role card (docs, research, design, translation, etc.). Roles proceed in order based on the previous output, pass a quality gate, and the host summarizes and returns the final deliverable. All role models go through the framework model routing (session active_model + fallback chain), never hardcoding specific models; each role may declare a series preference to avoid same-channel rate-limiting. Use when the user needs "role-based division of labor across different models within the same session". Trigger words: multi-model team, team skill, role card, multi-model collaboration, role division, quality gate, host, model routing.
metadata:
  builtin_skill_version: "1.2.0"
  qwenpaw:
    emoji: "🤝"
---

# Multi-Model Team Collaboration · Role-Card Edition

> [简体](../multi_model_team_orchestrator-zh/SKILL.md) ｜ English ｜ [繁體](../multi_model_team_orchestrator-zh-TW/SKILL.md)

This skill organizes a configurable multi-model team using "role cards". Core idea: **a team = a set of role cards**.
Each card is a responsibility unit declaring what it does, what it takes, what it delivers, and which kind of model it uses; the host advances card by card, each card's output is the next card's input, and the host summarizes and returns at the end.

## When to Use

- The user explicitly asks for **role-based division of labor** across **different models** within the same session ("write + review + translate by roles", "run by roles").
- The task needs clear role boundaries + a quality gate, and model division should follow the session model routing (not hardcode a model).
- You want multi-model complementarity to reduce single-model blind spots and improve output quality.

## When Not to Use

- The user only wants a single model to finish the task directly; no role division needed.
- It is just simple Q&A that needs no role division or gate.

## Role Cards Overview

Default four cards (add/remove any role card):

| Card | Role | Position | Model routing |
|----|------|------|----------|
| Card 0 | Host | Orchestrate + summarize | Session general routing |
| Card 1 | Write-Code | Implement (executor) | Session routing / series preference |
| Card 2 | Test | Verify (executor) | Session routing / series preference |
| Card 3 | Review | Gate-keeping | Session routing / series preference |

> Custom roles (docs, research, design, translation, …) — just add a card with the same template.

---

## ⚠️ Key Mechanism: How roles truly land on "different models"

**This is the most easily misunderstood and most critical point — read it first.**

This skill itself is a **prompt protocol** — it defines *who does what, when, and in what format*, but **it cannot switch models mid-step by itself**. Whether "write-code uses model A, review uses model B" actually happens depends on how you implement it:

**Facts (framework level)**:
- Within one agent / one session there is **only one `active_model`** (plus its fallback chain). Steps run on the same model in sequence; the model does **not** change between cards automatically.
- The subagent tool `spawn_subagent` has **no per-role model parameter**; the subagent model comes from a single `subagent_model` slot in the agent config (**one per agent, shared by all subagents**). It can do "main/sub two levels", not "one model per role".

**Three ways to implement — pick as needed**:

| Way | One model per role? | How | Cost |
|------|:---:|------|------|
| **A · Single session, single model** | ❌ | All roles share the session `active_model` + fallback chain; division is by prompt, model unchanged | Zero config; "multi-model" is nominal only |
| **B · Single session + subagents** | ⚠️ two levels | Use `spawn_subagent` to offload some roles to subagents, which use the `subagent_model` slot | Must set `subagent_model` in agent config; **main/sub two levels only**, not per role |
| **C · Multi-agent orchestration** | ✅ | **Give each role its own agent, each with its own `active_model`**; the host dispatches via `chat_with_agent` | Must **pre-configure multiple agents in the system** (changes system config); this is the true "one model per role" answer |

**Conclusion**:
- If you only want the *form* of division + gate, use **Way A** — works out of the box.
- To truly run **different models per role**, use **Way C**: first create one agent per role (each with a different provider/model), then the host dispatches them one by one via `chat_with_agent`. The skill provides the orchestration protocol; the agent config provides where the model comes from.
- Way B is a middle ground: useful when you want sub-tasks on a cheaper model, but don't expect per-role models from it.

> In short: **the skill defines *how to collaborate*; the model comes from agent/routing config.** For true multi-model, configure agents first (C), then orchestrate with this skill's card order.

### Way C implementation template (QwenPaw)

```
Role        → agent         → model
Host          agent-host      active_model = <general main model>
Write-Code    agent-coder     active_model = <coding-oriented / series 1>
Test          agent-tester    active_model = <series 2, avoid same-channel rate-limit>
Review        agent-review    active_model = <series 3>
```

The host (current session) calls `chat_with_agent(to_agent="agent-coder", text="<task card>")` for each role,
uses the output as the next role's input, advances in order; the gate agent returns pass/reject, and on reject the corresponding agent re-runs.

---

## Card 0 · Host (Orchestration)

- **Responsibility**: Set the task target and final deliverable; confirm all role cards' boundaries and collaboration rules; advance the card order; summarize each card's output into the final deliverable and return it to the session.
- **Input**: user task.
- **Output format**:
  ```
  【任务卡】
  任务目标：...
  最终交付物：...
  角色分工：主持人=统筹/汇总；各执行卡=按职责实现/验证/把关
  角色模型路由：主持人=会话通用路由；各执行卡=默认会话路由，可按卡声明系列偏好防限流
  协作规则：执行卡按前序产出逐级推进；门禁不过则整改后重跑，直到通过或达整改轮上限；最终由主持人汇总回传
  ```
- **Model routing**: session general routing (session active_model + fallback chain), auto-resolved by the framework; or, in Way C, the host dispatches to role agents.
- **Boundary**: coordinates and summarizes only; **does not produce any executor/gate output**.

---

## Card 1 · Write-Code (Implementation)

- **Responsibility**: Based on the host's task card, produce executable code.
- **Input**: Card 0's task card.
- **Output format**:
  ```
  【写代码产出】
  角色产出内容：（代码 / 实现说明）
  实现说明：...
  潜在风险点：...
  ```
- **Model routing**: session routing by default; if a different series is needed to avoid same-channel rate-limiting, declare a "series preference" and the routing will filter and auto-select; in Way C the role's own agent `active_model` decides.

---

## Card 2 · Test (Verification)

- **Responsibility**: Test Card 1's code; give verifiable test conclusions, discovered defects, and fix suggestions.
- **Input**: Card 1's output.
- **Output format**:
  ```
  【测试产出】
  角色产出内容：（测试结论）
  发现的缺陷：...
  修复建议：...
  ```
- **Model routing**: same as Card 1.

---

## Card 3 · Review (Gate)

- **Responsibility**: Review prior output per predefined rules, mark problems, give revision suggestions, and output a pass/reject conclusion.
- **Input**: Card 2's output (and prior code).
- **Output format**:
  ```
  【审核产出】
  把关结论：通过 / 打回
  问题标记：...
  修改意见：...
  ```
- **Gate rules**:
  - Conclusion "打回" (reject) → the host summarizes the suggestions, asks the corresponding card to revise, then re-runs "execution + gate" until pass or the revision-round limit.
  - Conclusion "通过" (pass) → proceed to Card 4 wrap-up.
- **Model routing**: same as Card 1.

---

## Card 4 · Host Return (Wrap-up)

- **Responsibility**: Summarize the gate conclusion and needed revisions, form the final deliverable, and return it to the session.
- **Output format**:
  ```
  【最终交付】
  最终成果：...
  把关结论：...
  交付说明：...
  ```

---

## Full Example: One multi-model collaboration run

**User input**:
> Help me write a Python function that checks whether an integer is prime, with tests.

**Card 0 · Host → Task Card**
```
【任务卡】
任务目标：实现 is_prime(n) 并附带单元测试
最终交付物：可运行的函数 + 通过的测试
角色分工：主持人=统筹/汇总；写代码=实现；测试=验证；审核=把关
角色模型路由：方式 A（单会话路由）——本示例模型不逐角色切换
协作规则：写代码→测试→审核；审核打回则整改重跑；主持人汇总回传
```

**Card 1 · Write-Code → output**
```
【写代码产出】
角色产出内容：
  def is_prime(n):
      if n < 2: return False
      for i in range(2, int(n**0.5)+1):
          if n % i == 0: return False
      return True
实现说明：试除法，复杂度 O(√n)
潜在风险点：大整数时较慢；未处理非整数输入
```

**Card 2 · Test → output**
```
【测试产出】
角色产出内容：对 [1,2,3,4,9,17,25] 断言 → 期望 [F,T,T,F,F,T,F]，实际一致，全部通过
发现的缺陷：n 传入浮点数（如 4.0）时 range 会报 TypeError
修复建议：入口加 int 校验或类型注解限定
```

**Card 3 · Review → output**
```
【审核产出】
把关结论：打回
问题标记：未对非整数输入做防御，测试已暴露
修改意见：在函数首行加 `if not isinstance(n, int): return False`
```

**(Host summarizes → Write-Code revises → Test re-runs → Review re-runs)**

```
【审核产出】（第二轮）
把关结论：通过
问题标记：无
修改意见：-
```

**Card 4 · Host → Final Deliverable**
```
【最终交付】
最终成果：is_prime(n)（含非整数防御）+ 单元测试，全部通过
把关结论：通过
交付说明：函数与测试见上；如需支持任意精度大数，可后续换 Miller-Rabin
```

> This example demonstrates the full loop: **card-order advance + gate reject + revision re-run + summary return**.
> If you switch to **Way C**, Cards 1/2/3 outputs come from three independent agents (`agent-coder` / `agent-tester` / `agent-review`, each on a different model), dispatched by the host via `chat_with_agent` — the flow is identical.

---

## Custom Role Card Template

To add a card, copy and fill in:

```
## 卡 N · {Role name}（{Position: executor/gate}）
- 职责：...
- 输入：上一步产出
- 输出格式：
  【{角色名}产出】
  角色产出内容：...
  输出说明：...
  潜在风险点/问题标记：...
- 模型路由：默认会话路由（方式 A）；或指定对应 agent（方式 C，各配不同模型）；可声明系列偏好防限流
```

---

## Key Rules

1. **Host orchestrates only, no overreach**: does not produce any executor/gate output.
2. **Role cards and model routing are configurable**: cards can be added/removed/changed; models always go through framework routing, never hardcoded.
3. **Gate cannot be skipped**: the gate conclusion must appear paired with the previous card's output; no delivery without passing.
4. **Each step based on previous output**: the next card advances only from the previous card's output; no skipping or unfounded repetition.
5. **Independent model billing**: each card's model call is billed independently; control reasonably via division and routing.
6. **Structured output**: use the fixed formats (task card / role output / gate output / final deliverable) throughout for verifiability and a clear endpoint.
7. **For true multi-model, configure agents (Way C)**: the skill only defines the collaboration protocol; "one model per role" needs multiple pre-configured agents, each with its own `active_model`, dispatched by the host via `chat_with_agent`.

## Common Errors

- **Hardcoding four roles**: this skill is configurable — add/remove/change any role card.
- **Host producing output**: the host only orchestrates and summarizes; all output comes from the corresponding cards.
- **Skipping or unfoundedly repeating the gate**: the gate must pair with the previous card's output; after reject, revise and re-run per the summary.
- **Hardcoding specific models**: never hardcode model names; always go through framework routing (active_model + fallback chain), only series preferences are allowed.
- **Assuming the skill auto-switches models**: a single session has only one `active_model`; models do not change between steps, and subagents only give main/sub two levels. For "one model per role", use Way C (multi-agent orchestration).

---

> Maintained by **gcy529** · More skills on [GitHub](https://github.com/gcy529) · WeChat official account **韭菜超先生**
