#!/usr/bin/env python3
"""Pomodoro timer with session history saved to CSV."""

import time
import csv
import os
import sys
import subprocess
from datetime import datetime

WORK_MIN = 25
SHORT_BREAK_MIN = 5
LONG_BREAK_MIN = 15
LONG_BREAK_INTERVAL = 4
CSV_FILE = os.path.join(os.path.dirname(__file__), "sessions.csv")

COLORS = {
    "red": "\033[91m",
    "green": "\033[92m",
    "yellow": "\033[93m",
    "cyan": "\033[96m",
    "bold": "\033[1m",
    "reset": "\033[0m",
}


def c(text, *styles):
    return "".join(COLORS[s] for s in styles) + text + COLORS["reset"]


def notify(title, message):
    try:
        subprocess.run(
            ["osascript", "-e", f'display notification "{message}" with title "{title}"'],
            capture_output=True,
        )
    except Exception:
        pass


def save_session(session_type, duration_min, completed):
    fieldnames = ["timestamp", "type", "duration_min", "completed"]
    write_header = not os.path.exists(CSV_FILE)
    with open(CSV_FILE, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if write_header:
            writer.writeheader()
        writer.writerow({
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "type": session_type,
            "duration_min": duration_min,
            "completed": completed,
        })


def show_stats():
    if not os.path.exists(CSV_FILE):
        print(c("まだセッション履歴がありません。", "yellow"))
        return
    work_done = 0
    total = 0
    with open(CSV_FILE, newline="") as f:
        for row in csv.DictReader(f):
            total += 1
            if row["type"] == "work" and row["completed"] == "True":
                work_done += 1
    print(c(f"\n📊 セッション履歴", "bold", "cyan"))
    print(f"  完了した作業セッション: {c(str(work_done), 'bold')} 件")
    print(f"  合計集中時間: {c(str(work_done * WORK_MIN), 'bold')} 分")
    print(f"  総記録セッション数: {total} 件\n")


def countdown(total_seconds, label, color):
    if total_seconds <= 0:
        return True
    start = time.time()
    try:
        while True:
            elapsed = time.time() - start
            remaining = max(0, total_seconds - elapsed)
            mins, secs = divmod(int(remaining), 60)
            bar_len = 30
            filled = int(bar_len * elapsed / total_seconds)
            bar = "█" * filled + "░" * (bar_len - filled)
            print(
                f"\r  {c(label, color, 'bold')}  "
                f"{c(f'{mins:02d}:{secs:02d}', 'bold')}  "
                f"[{c(bar, color)}]",
                end="",
                flush=True,
            )
            if remaining <= 0:
                break
            time.sleep(0.5)
        print()
        return True
    except KeyboardInterrupt:
        print()
        return False


def run_session(label, duration_min, color, session_type):
    print(c(f"\n⏱  {label} スタート！ ({duration_min}分)", "bold"))
    completed = countdown(duration_min * 60, label, color)
    save_session(session_type, duration_min, completed)
    if completed:
        notify("Pomodoro", f"{label} 終了！")
        print(c(f"  ✅ {label} 完了！", "green", "bold"))
    else:
        print(c("  ⏹  中断しました。", "yellow"))
    return completed


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "stats":
        show_stats()
        return

    print(c("\n🍅 Pomodoro タイマー", "bold", "red"))
    print(c("  Ctrl+C で現在のセッションをスキップ / 2回で終了\n", "yellow"))

    session_count = 0
    try:
        while True:
            session_count += 1
            print(c(f"  セッション #{session_count}", "cyan"))

            ok = run_session("集中タイム", WORK_MIN, "red", "work")
            if not ok:
                ans = input(c("  続けますか？ [y/N]: ", "yellow")).strip().lower()
                if ans != "y":
                    break
                continue

            if session_count % LONG_BREAK_INTERVAL == 0:
                input(c("\n  長休憩の準備ができたらEnterを押してください...", "cyan"))
                run_session("長休憩", LONG_BREAK_MIN, "green", "long_break")
            else:
                input(c("\n  短休憩の準備ができたらEnterを押してください...", "cyan"))
                run_session("短休憩", SHORT_BREAK_MIN, "green", "short_break")

            input(c("\n  次のセッションを始めるにはEnterを押してください...", "cyan"))

    except KeyboardInterrupt:
        print(c("\n\n  お疲れ様でした！👋", "bold", "green"))

    show_stats()


if __name__ == "__main__":
    main()
