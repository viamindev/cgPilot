# Choosing a model for CG work

These starting points reflect the capabilities and controls documented below. No head-to-head CG benchmark was run. Check the models available in the active client. Keep an artist's existing selection unless asked to change it.

## Match effort to the decision

| Task | Codex | Claude Code |
| --- | --- | --- |
| Lead a shot, match a reference, plan assets or review a first pass | GPT-6.3 Astra · `high` | Opus 5.5 · `medium` |
| Resolve camera geometry, contact, shading or timing that survived a first correction | Astra · `xhigh` | Opus · `high` |
| Review a difficult sequence or debug several interacting systems | Astra · `max` for one bounded comparison if needed | Opus · `xhigh` if available and useful |
| Independently review a model in the composition and its rendered surfaces | GPT-6.3 Astra · `medium` | Opus · `low` |
| Scout for assets or compare listings | GPT-6.2 Sol · `medium` when separately selectable | Sonnet · `medium` |
| Rename approved outputs or check path lists | Use a deterministic helper. If interpretation is needed, try Sol. | Use a deterministic helper. For ambiguous lists, try Sonnet. |

**Start with evidence.** A crop at the right viewing distance, an intact source link or a shaded comparison often helps more than another reasoning level. A stronger model cannot infer missing image data or grant access to scene software. Prefer one lead, one useful independent task and a single writer.

## Reviewer settings

These settings apply only to the [independent review](team.md#independent-review). Leave the lead and Scout unchanged. Prefer an equivalent view or a more informative crop before raising effort.

- **Codex** uses `cgpilot_reviewer` with `gpt-6.3-astra` and `model_reasoning_effort = "medium"`. In a skill-only install request the same pair when available and allowed. Model and effort in a [custom role](https://learn.chatgpt.com/docs/agent-configuration/subagents) take precedence over invocation defaults. The role instructions restrict the task to reading supplied evidence. Parent tool permissions still apply.
- **Claude Code** uses `cgpilot-reviewer` with `model: opus`, `effort: low` and only the Read tool. This is a cost-conscious starting point for a bounded visual check. For a disputed construction detail or ambiguous material response, try one focused second opinion at `medium` when supported. Check the resolved model and effort. Provider settings or environment overrides can change the request. See [subagent effort](https://code.claude.com/docs/en/sub-agents#choose-an-effort-level).

Use the client's own reviewer. Keep private assets within the authorized workspace. If a requested model is unavailable, use the [fallback](team.md#independent-review) and state what actually ran.

## Codex

For this workflow, **High+** means start at `high` and step up only for a specific unresolved decision. Use the actual setting `high`, `xhigh` or `max` where available. In the CLI, start a session as follows or choose the effort with `/model`.

```sh
codex -m gpt-6.3-astra -c 'model_reasoning_effort="high"'
```

The Codex Scout inherits the session's choices unless explicitly configured otherwise. For an independent, lower-cost search, choose Sol when the client and the artist allow that assignment. Read [Codex model selection](https://learn.chatgpt.com/docs/models) for availability and [GPT-6.3 Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra) for supported effort levels.

## Claude Code

Start a normal session with `claude --model opus --effort medium`. For a complex reference match use `claude --model opus --effort high`. For a bounded, well-defined task try `claude --model sonnet --effort medium` and skip Scout when it would duplicate the work.

The supplied Claude Scout requests `model: sonnet` and `effort: medium`. Its tools are limited to reading, searching and fetching information. The lead handles downloads, binary probes and native edits. The aliases can resolve to different versions by provider. Check `/model` for the actual selection and limits. See [Claude Code model and effort settings](https://code.claude.com/docs/en/model-config) and [custom subagents](https://code.claude.com/docs/en/sub-agents).

## Compare before spending more

Keep the brief, input crop, camera and available tools constant. Ask each run to locate the largest visible error, explain its cause and suggest one affordable test. Compare the observed improvement, time and usage. Retain the lighter setting if both lead to the same usable decision.
