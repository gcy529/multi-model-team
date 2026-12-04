---
name: multi_model_team_orchestrator
description: Organize a configurable multi-model team collaboration within a single session, using "role cards". Each role card declares that role's responsibility, input, output format and model-routing preference; the default set is four cards (host, write-code, test, review), and you can add or remove any role card (docs, research, design, translation, etc.). Roles proceed in order based on the previous output, pass a quality gate, and the host summarizes and returns the final deliverable. All role models go through the framework model routing (session active_model + fallback chain), never hardcoding specific models; each role may declare a series preference to avoid same-channel rate-limiting. Use when the user needs "role-based division of labor across different models within the same session". Trigger words: multi-model team, team skill, role card, multi-model collaboration, role division, quality gate, host, model routing.
metadata:
  builtin_skill_version: "1.1.0"
  qwenpaw:
    emoji: "🤝"
---

# Multi-Model Team Collaboration · Role Cards

> [简体](../multi_model_team_orchestrator-zh/SKILL.md) ｜ English ｜ [繁體](../multi_model_team_orchestrator-zh-TW/SKILL.md)

This skill organizes a configurable multi-model team with "role cards". The core idea:
**a team = a set of role cards**. Each card is a responsibility unit declaring what it
*does, takes, delivers, and which kind of model it uses*. The host advances the cards in
order; each card's output is the next card's input, and the host finally summarizes and
returns the deliverable.

## When to Use

- The user explicitly asks for **role-based division of labor** within the same session, with **different models** collaborating on the same task ("split write + review + translate", "run by role").
- The task needs clear role boundaries plus a quality gate, and model assignment should follow session model routing (not hardcoded models).
- You want multi-model complementarity to reduce single-model blind spots and improve output quality.

## When Not to Use

- The user just wants a single model to finish the task directly; no role division needed.
- It is a simple Q&A that needs no role division or gate.

## Role Cards Overview

Default four cards (any role card can be added/removed):

| Card | Role | Position | Model routing |
|------|------|----------|---------------|
| Card 0 | Host | Orchestration + summary return | Session general routing |
| Card 1 | Write-Code | Implementation (executor) | Session routing / may declare series preference |
| Card 2 | Test | Verification (executor) | Session routing / may declare series preference |
| Card 3 | Review | Gate-keeping (gate) | Session routing / may declare series preference |

> Custom roles (docs, research, design, translation…) are added as a new card using the same template.

---

## Card 0 · Host (Orchestration)

- **Responsibility**: Define the task target and final deliverable; confirm the division boundaries and collaboration rules of all role cards; advance the card order; summarize each card's output into the final deliverable and return it to the session.
- **Input**: the user's task.
- **Output format**:
  ```
  【Task Card】
  Task target: ...
  Final deliverable: ...
  Role division: Host = orchestration/summary; each executor card = implement/verify/gate by responsibility
  Model routing: Host = session general routing; each executor card = default session routing, may declare a series preference to avoid rate-limiting
  Collaboration rules: executor cards proceed in order based on previous output; if the gate fails, revise and rerun until it passes or the revision-round limit is reached; the host finally summarizes and returns
  ```
- **Model routing**: session general routing (session active_model + fallback chain), auto-resolved by the framework.
- **Boundary**: only orchestrates and summarizes; **never produces any executor/gate card's output itself**.

---

## Card 1 · Write-Code (Implementation)

- **Responsibility**: Based on the host's task card, produce executable code.
- **Input**: Card 0's task card.
- **Output format**:
  ```
  【Write-Code Output】
  Role output: (code / implementation notes)
  Implementation notes: ...
  Potential risks: ...
  ```
- **Model routing**: default session routing; if a different series from other cards is needed to avoid same-channel rate-limiting, declare a "series preference" and the framework routing filters and selects automatically.

---

## Card 2 · Test (Verification)

- **Responsibility**: Test Card 1's code, giving verifiable test conclusions, discovered defects and fix suggestions.
- **Input**: Card 1's output.
- **Output format**:
  ```
  【Test Output】
  Role output: (test conclusions)
  Discovered defects: ...
  Fix suggestions: ...
  ```
- **Model routing**: same as Card 1.

---

## Card 3 · Review (Gate)

- **Responsibility**: Review the previous output by predefined rules, mark problems, give modification suggestions, and output a "pass / reject" conclusion.
- **Input**: Card 2's output (and the earlier code).
- **Output format**:
  ```
  【Review Output】
  Gate conclusion: pass / reject
  Problem marks: ...
  Modification suggestions: ...
  ```
- **Gate rules**:
  - Conclusion "reject" → the host summarizes the suggestions, has the corresponding card revise accordingly, then reruns "execution + gate" until it passes or the revision-round limit is reached.
  - Conclusion "pass" → proceed to Card 4 for summary return.
- **Model routing**: same as Card 1.

---

## Card 4 · Host Return (Wrap-up)

- **Responsibility**: Summarize the gate conclusion and necessary modification suggestions, form the final deliverable, and return it to the session.
- **Output format**:
  ```
  【Final Deliverable】
  Final result: ...
  Gate conclusion: ...
  Delivery notes: ...
  ```

---

## Custom Role Card Template

To add a card, copy the template below:

```
## Card N · {Role name} ({Position: executor/gate})
- Responsibility: ...
- Input: previous output
- Output format:
  【{Role} Output】
  Role output: ...
  Output notes: ...
  Potential risks / problem marks: ...
- Model routing: default session routing; may declare a series preference to avoid rate-limiting
```

---

## Key Rules

1. **Host orchestrates only, no overreach**: never produces any executor/gate output.
2. **Role cards and model routing are both configurable**: cards can be added/removed/changed; models always go through framework routing, never hardcoded.
3. **Gate cannot be skipped**: the gate conclusion must appear in pair with the previous card's output; no delivery if not passed.
4. **Proceed step by step from previous output**: the next card only advances from the previous card's output; no skipping or unjustified repetition.
5. **Independent model billing**: each card's model call is billed independently, controlled reasonably by division and routing.
6. **Structured output**: use the fixed "task card / role output / gate output / final deliverable" format throughout, ensuring verifiability and a clear endpoint.

## Common Errors

- **Hardcoding four roles**: this skill is configurable; add/remove/change any role card as needed.
- **Host doing the output**: the host only orchestrates and summarizes; all output comes from the corresponding cards.
- **Skipping or unjustified repetition of the gate**: the gate must pair with the previous card's output; after a reject, revise by the summarized suggestions and rerun.
- **Hardcoding specific models**: never hardcode model names; always go through framework model routing (active_model + fallback chain), only a series preference is allowed.

---

> Maintained by **gcy529** · More skills on [GitHub](https://github.com/gcy529) · Follow WeChat official account **韭菜超先生**
