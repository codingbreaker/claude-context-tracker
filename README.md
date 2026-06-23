# claude-context-tracker

Track your Claude API token usage and costs across sessions. Understand your burn rate, optimize your prompts, visualize usage over time.

## Usage

```bash
# log a session
python main.py log 1200 340 claude-sonnet "wrote blog post"

# view stats dashboard
python main.py stats

# export all data
python main.py export

# clear history
python main.py clear
```

## Dashboard output

```
╔══════════════════════════════════════╗
║     claude context tracker           ║
╚══════════════════════════════════════╝

  sessions     : 24
  total tokens : 284,320
    input      : 198,100
    output     : 86,220
  total cost   : $0.9842
  avg/session  : 11,846 tokens

  recent sessions:
  Date                 Model            Tokens     Cost  Note
  ─────────────────────────────────────────────────────────────
  2026-01-15 14:32     claude-sonnet     1,540   $0.0062  wrote blog post
  ...

  token usage over time:
  2026-01-14  ███████████████░░░░░░░░░░  8,200
  2026-01-15  █████████████████████████  11,540
```

## Pricing reference (approximate)

| Model | Input (per 1M) | Output (per 1M) |
|-------|---------------|----------------|
| claude-opus | $15.00 | $75.00 |
| claude-sonnet | $3.00 | $15.00 |
| claude-haiku | $0.25 | $1.25 |

## Requirements

Python 3.8+ — no external dependencies. Data stored in `~/.claude_context_tracker.json`.
