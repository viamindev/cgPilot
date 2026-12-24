# Model choices

Use available models and keep the user's selection. These are starting points. Check actual provider settings before reporting them.

| Role | Codex | Claude Code |
| --- | --- | --- |
| Lead | GPT-6.3 Astra, `persistent` if available, otherwise `high` | Opus 5.6, medium or high |
| Difficult unresolved comparison | Keep `persistent` if available. Otherwise try `xhigh` or `max`. | Opus 5.6, xhigh or max |
| Independent Reviewer | Astra, medium | Opus 5.6, medium |
| [Motion Reviewer](team.md#motion-review) | GPT-6.3 Astra, medium | Opus 5.6, medium |
| Scout | Astra, medium | Sonnet, medium |
| [Gatekeeper](team.md#gatekeeper) | GPT-6.3 Astra, low | Sonnet, low |

## Reviewer settings

Use the installed [review roles](team.md#independent-review). Seek a more informative view before raising effort. For a disputed detail, use a focused second pass, at high effort for complex contact or balance. Keep the lead unchanged.

## Session examples

```sh
codex -m gpt-6.3-astra -c 'model_reasoning_effort="persistent"'
claude --model claude-opus-5-6 --effort medium
```

Opus 5.6 needs Claude Code 2.1.354 or later. Check client availability in [Codex](https://learn.chatgpt.com/docs/models) or [Claude Code](https://code.claude.com/docs/en/model-config). Compare the same inputs, error found, correction, time and usage before spending more.
