"""
claude-context-tracker
Track, visualize, and manage your Claude API context usage across sessions.
Helps you understand token burn rate and optimize your prompts.
"""

import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path


DATA_FILE = Path.home() / ".claude_context_tracker.json"


def load_data() -> dict:
    if DATA_FILE.exists():
        with open(DATA_FILE) as f:
            return json.load(f)
    return {"sessions": [], "total_input": 0, "total_output": 0}


def save_data(data: dict):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def log_usage(input_tokens: int, output_tokens: int, model: str = "claude-sonnet", note: str = ""):
    data = load_data()
    session = {
        "timestamp": datetime.now().isoformat(),
        "model": model,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": input_tokens + output_tokens,
        "note": note,
        "cost_usd": estimate_cost(input_tokens, output_tokens, model),
    }
    data["sessions"].append(session)
    data["total_input"]  += input_tokens
    data["total_output"] += output_tokens
    save_data(data)
    print(f"[logged] {input_tokens}in + {output_tokens}out = {input_tokens+output_tokens} tokens  (${session['cost_usd']:.4f})")


def estimate_cost(input_tokens: int, output_tokens: int, model: str) -> float:
    # Pricing per 1M tokens (approximate, check anthropic.com for latest)
    PRICING = {
        "claude-opus":   {"input": 15.00, "output": 75.00},
        "claude-sonnet": {"input":  3.00, "output": 15.00},
        "claude-haiku":  {"input":  0.25, "output":  1.25},
    }
    for key, prices in PRICING.items():
        if key in model.lower():
            return (input_tokens * prices["input"] + output_tokens * prices["output"]) / 1_000_000
    return 0.0


def bar(value: int, max_value: int, width: int = 30) -> str:
    if max_value == 0:
        return "░" * width
    filled = int((value / max_value) * width)
    return "█" * filled + "░" * (width - filled)


def show_stats():
    data = load_data()
    sessions = data["sessions"]
    if not sessions:
        print("no sessions logged yet.")
        print("usage: python main.py log <input_tokens> <output_tokens> [model] [note]")
        return

    total_input  = data["total_input"]
    total_output = data["total_output"]
    total_tokens = total_input + total_output
    total_cost   = sum(s["cost_usd"] for s in sessions)

    print("\n╔══════════════════════════════════════╗")
    print("║     claude context tracker           ║")
    print("╚══════════════════════════════════════╝\n")
    print(f"  sessions     : {len(sessions)}")
    print(f"  total tokens : {total_tokens:,}")
    print(f"    input      : {total_input:,}")
    print(f"    output     : {total_output:,}")
    print(f"  total cost   : ${total_cost:.4f}")

    if sessions:
        avg = total_tokens // len(sessions)
        print(f"  avg/session  : {avg:,} tokens")

    print("\n  recent sessions:")
    print(f"  {'Date':<20} {'Model':<16} {'Tokens':>8} {'Cost':>8}  Note")
    print("  " + "─" * 65)
    for s in sessions[-10:][::-1]:
        date  = s["timestamp"][:16].replace("T", " ")
        model = s["model"][:14]
        tok   = s["total_tokens"]
        cost  = f"${s['cost_usd']:.4f}"
        note  = s.get("note", "")[:20]
        print(f"  {date:<20} {model:<16} {tok:>8,} {cost:>8}  {note}")

    if len(sessions) > 1:
        print("\n  token usage over time:")
        max_tok = max(s["total_tokens"] for s in sessions)
        for s in sessions[-7:]:
            b = bar(s["total_tokens"], max_tok, 25)
            d = s["timestamp"][:10]
            print(f"  {d}  {b}  {s['total_tokens']:,}")

    print()


def clear_data():
    if DATA_FILE.exists():
        DATA_FILE.unlink()
    print("[cleared] all session data deleted")


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("stats", "show", ""):
        show_stats()
        return

    cmd = sys.argv[1]

    if cmd == "log":
        if len(sys.argv) < 4:
            print("Usage: python main.py log <input_tokens> <output_tokens> [model] [note]")
            sys.exit(1)
        input_t = int(sys.argv[2])
        output_t = int(sys.argv[3])
        model = sys.argv[4] if len(sys.argv) > 4 else "claude-sonnet"
        note  = " ".join(sys.argv[5:]) if len(sys.argv) > 5 else ""
        log_usage(input_t, output_t, model, note)

    elif cmd == "clear":
        clear_data()

    elif cmd == "export":
        data = load_data()
        out = "context_history.json"
        with open(out, "w") as f:
            json.dump(data, f, indent=2)
        print(f"[exported] {out}")

    else:
        print(f"unknown command: {cmd}")
        print("commands: stats, log, clear, export")


if __name__ == "__main__":
    main()
