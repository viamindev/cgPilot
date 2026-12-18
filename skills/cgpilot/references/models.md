# Model choices

Use available models and keep the user's selection. These are starting points. Check actual provider settings before reporting them.

| Role | Codex | Claude Code |
| --- | --- | --- |
| Lead | GPT-6.3 Astra, `persistent` if available, otherwise `high` | Opus, medium or high |
| Difficult unresolved comparison | Keep `persistent` if available. Otherwise try `xhigh` or `max`. | Opus, high or xhigh if available |
| Independent Reviewer | Astra, medium | Opus, low |
| [Anatomy Reviewer](team.md#anatomy-review) | GPT-6.3 Astra, high | Opus, high |
| Scout | Inherit, or Sol medium if authorized | Sonnet, medium |
| [Gatekeeper](team.md#gatekeeper) | GPT-6.3 Astra, medium | Sonnet, medium |

## Reviewer settings

Use the installed [review roles](team.md#independent-review). Seek a more informative view before raising effort. For a disputed detail, use a focused second pass. Keep the lead unchanged.

## Session examples

```sh
codex -m gpt-6.3-astra -c 'model_reasoning_effort="persistent"'
claude --model opus --effort medium
```

Check client availability in [Codex](https://learn.chatgpt.com/docs/models) or [Claude Code](https://code.claude.com/docs/en/model-config). Compare the same inputs, error found, correction, time and usage before spending more.
