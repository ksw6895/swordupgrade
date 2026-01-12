# -*- coding: utf-8 -*-
import argparse
import sys
import re
import time

import pyautogui
import pyperclip

try:
    import pygetwindow as gw
except Exception:
    gw = None

RESULT_RE = re.compile(r"(강화 성공|강화 유지|강화 파괴)")

COMMAND_TEXT = "/강화"
DEFAULT_TARGET_LEVEL = 17
DEFAULT_COPY_MODE = "drag"
DEFAULT_TAIL_PAGES = 3
DEFAULT_INPUT_MODE = "type"
DEFAULT_TYPE_INTERVAL = 0.02
CLIPBOARD_WAIT = 1.5
CLIPBOARD_POLL = 0.05
COPY_RETRIES = 2
POLL_INTERVAL = 0.5
RESPONSE_TIMEOUT = 20.0
AFTER_SEND_DELAY = 0.8
SELECTION_SETTLE = 0.1
DRAG_DURATION = 0.2
TAB_DELAY = 0.3
FAST_MODE_GAP = 4
FAST_SEND_INTERVAL = 0.5
FAST_MODE_DEFAULT = True


def parse_args():
    parser = argparse.ArgumentParser(
        description="KakaoTalk PC enhancement macro (stops at target level)."
    )
    parser.add_argument("--target", type=int, default=DEFAULT_TARGET_LEVEL)
    parser.add_argument("--title", default="", help="Window title keyword (optional).")
    parser.add_argument("--no-calibrate", action="store_true")
    parser.add_argument("--timeout", type=float, default=RESPONSE_TIMEOUT)
    parser.add_argument(
        "--copy-mode",
        choices=["tail", "full", "drag"],
        default=DEFAULT_COPY_MODE,
        help="Copy mode: tail (default), full, or drag.",
    )
    parser.add_argument(
        "--tail-pages",
        type=int,
        default=DEFAULT_TAIL_PAGES,
        help="PageUp count when using tail copy mode.",
    )
    parser.add_argument(
        "--input-mode",
        choices=["type", "paste"],
        default=DEFAULT_INPUT_MODE,
        help="How to input /강화: type (default) or paste.",
    )
    parser.add_argument(
        "--type-interval",
        type=float,
        default=DEFAULT_TYPE_INTERVAL,
        help="Typing interval (seconds) when input mode is type.",
    )
    parser.add_argument(
        "--prompt-target",
        action="store_true",
        help="Prompt for target level at startup (overrides --target).",
    )
    return parser.parse_args()


def prompt_target():
    while True:
        raw = input("Stop at which level? (e.g., 17): ").strip()
        if not raw:
            return DEFAULT_TARGET_LEVEL
        try:
            value = int(raw)
        except ValueError:
            print("Please enter a number.")
            continue
        if value <= 0:
            print("Target must be positive.")
            continue
        return value


def activate_window(title_keyword):
    if not title_keyword:
        return True
    if gw is None:
        print("pygetwindow not available; cannot activate by title.")
        return False
    wins = gw.getWindowsWithTitle(title_keyword)
    if not wins:
        print(f"No window matches title keyword: {title_keyword!r}")
        return False
    wins[0].activate()
    time.sleep(0.5)
    return True


def calibrate_positions(copy_mode):
    print("Move mouse over the chat history area, then press Enter here.")
    input()
    chat_pos = pyautogui.position()
    drag_start = None
    drag_end = None
    if copy_mode == "drag":
        print("Move mouse to drag start (bottom-right of visible chat), then press Enter.")
        input()
        drag_start = pyautogui.position()
        print("Move mouse to drag end (top-left of visible chat), then press Enter.")
        input()
        drag_end = pyautogui.position()
    print("Move mouse over the input box, then press Enter here.")
    input()
    input_pos = pyautogui.position()
    return chat_pos, input_pos, drag_start, drag_end


def paste_text(text):
    prev = pyperclip.paste()
    pyperclip.copy(text)
    pyautogui.hotkey("ctrl", "v")
    pyperclip.copy(prev)


def copy_selected_text(prev_clip):
    marker = f"__KAKAO_COPY_{time.time()}__"
    pyperclip.copy(marker)
    pyautogui.hotkey("ctrl", "c")
    end_time = time.time() + CLIPBOARD_WAIT
    text = marker
    while time.time() < end_time:
        text = pyperclip.paste()
        if text != marker:
            break
        time.sleep(CLIPBOARD_POLL)
    pyperclip.copy(prev_clip)
    return "" if text == marker else text


def copy_chat_text(chat_pos, copy_mode, tail_pages, drag_start, drag_end, input_pos):
    prev = pyperclip.paste()
    if chat_pos:
        pyautogui.click(chat_pos)
    if copy_mode == "full":
        pyautogui.hotkey("ctrl", "a")
    elif copy_mode == "tail":
        pyautogui.press("end")
        time.sleep(SELECTION_SETTLE)
        pyautogui.keyDown("shift")
        for _ in range(max(1, tail_pages)):
            pyautogui.press("pageup")
            time.sleep(0.03)
        pyautogui.keyUp("shift")
    elif copy_mode == "drag":
        pyautogui.press("end")
        time.sleep(SELECTION_SETTLE)
        if drag_start and drag_end:
            pyautogui.moveTo(drag_start)
            pyautogui.dragTo(drag_end, duration=DRAG_DURATION, button="left")
        else:
            print("Drag copy requested without drag points; falling back to tail mode.")
            pyautogui.press("end")
            time.sleep(SELECTION_SETTLE)
            pyautogui.keyDown("shift")
            for _ in range(max(1, tail_pages)):
                pyautogui.press("pageup")
                time.sleep(0.03)
            pyautogui.keyUp("shift")
    time.sleep(SELECTION_SETTLE)
    chat_text = ""
    for _ in range(COPY_RETRIES):
        chat_text = copy_selected_text(prev)
        if chat_text.strip():
            break
        time.sleep(SELECTION_SETTLE)
    if input_pos:
        pyautogui.click(input_pos)
    return chat_text


def send_command(input_pos, input_mode, type_interval):
    if input_pos:
        pyautogui.click(input_pos)
    pyautogui.hotkey("ctrl", "a")
    pyautogui.press("backspace")
    if input_mode == "paste":
        paste_text(COMMAND_TEXT)
    else:
        pyautogui.write(COMMAND_TEXT, interval=max(0.0, type_interval))
    time.sleep(TAB_DELAY)
    pyautogui.press("tab")
    pyautogui.press("enter")


def latest_result(chat_text):
    matches = list(RESULT_RE.finditer(chat_text))
    if not matches:
        return 0, None, None, None
    last = matches[-1]
    tail = chat_text[last.start():]
    tail = strip_trailing_commands(tail)
    signature = f"{last.group(1)}|{tail}"
    return len(matches), last.group(1), tail, signature


def extract_level(tail):
    match = re.search(r"\+(\d+)\s*→\s*\+(\d+)", tail)
    if match:
        return int(match.group(2))
    levels = re.findall(r"\[\+(\d+)\]", tail)
    if levels:
        return int(levels[-1])
    return None


def last_non_empty_line(text):
    for line in reversed(text.splitlines()):
        stripped = line.strip()
        if stripped:
            return stripped
    return ""


def is_pending_command(chat_text):
    last_line = last_non_empty_line(chat_text)
    return last_line.endswith(COMMAND_TEXT)


def strip_trailing_commands(text):
    lines = text.splitlines()
    while lines and not lines[-1].strip():
        lines.pop()
    while lines and lines[-1].strip() == COMMAND_TEXT:
        lines.pop()
    return "\n".join(lines)


def wait_for_new_result(
    prev_count,
    prev_signature,
    chat_pos,
    timeout,
    copy_mode,
    tail_pages,
    drag_start,
    drag_end,
    input_pos,
):
    start = time.time()
    while time.time() - start < timeout:
        chat_text = copy_chat_text(
            chat_pos, copy_mode, tail_pages, drag_start, drag_end, input_pos
        )
        if is_pending_command(chat_text):
            time.sleep(POLL_INTERVAL)
            continue
        count, result_type, tail, signature = latest_result(chat_text)
        if signature and (count > prev_count or signature != prev_signature):
            return count, result_type, tail, signature
        time.sleep(POLL_INTERVAL)
    return prev_count, None, None, prev_signature


def poll_latest_result(
    prev_count,
    prev_signature,
    chat_pos,
    copy_mode,
    tail_pages,
    drag_start,
    drag_end,
    input_pos,
):
    chat_text = copy_chat_text(
        chat_pos, copy_mode, tail_pages, drag_start, drag_end, input_pos
    )
    count, result_type, tail, signature = latest_result(chat_text)
    if signature and (count > prev_count or signature != prev_signature):
        return count, result_type, tail, signature
    return prev_count, None, None, prev_signature


def should_fast_mode(current_level, target_level):
    if current_level is None:
        return FAST_MODE_DEFAULT
    return current_level <= target_level - FAST_MODE_GAP


def main():
    args = parse_args()
    if args.prompt_target or ("--target" not in sys.argv):
        args.target = prompt_target()
    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0.05

    if args.title and not activate_window(args.title):
        return

    if args.no_calibrate:
        if args.copy_mode == "drag":
            print("Drag copy mode requires calibration; rerun without --no-calibrate.")
            return
        chat_pos, input_pos, drag_start, drag_end = None, None, None, None
    else:
        chat_pos, input_pos, drag_start, drag_end = calibrate_positions(args.copy_mode)

    print("Starting in 3 seconds. Keep KakaoTalk in the foreground.")
    time.sleep(3)

    prev_text = copy_chat_text(
        chat_pos, args.copy_mode, args.tail_pages, drag_start, drag_end, input_pos
    )
    prev_count, prev_type, prev_tail, prev_signature = latest_result(prev_text)

    current_level = None
    if prev_type == "강화 파괴":
        current_level = 0
    elif prev_type:
        prev_level = extract_level(prev_tail)
        if prev_level is not None:
            current_level = prev_level
    attempts = 0

    while True:
        attempts += 1
        fast_mode = should_fast_mode(current_level, args.target)
        send_command(input_pos, args.input_mode, args.type_interval)
        if fast_mode:
            time.sleep(FAST_SEND_INTERVAL)
            prev_count, result_type, tail, prev_signature = poll_latest_result(
                prev_count,
                prev_signature,
                chat_pos,
                args.copy_mode,
                args.tail_pages,
                drag_start,
                drag_end,
                input_pos,
            )
            if result_type is None:
                continue
        else:
            time.sleep(AFTER_SEND_DELAY)
            prev_count, result_type, tail, prev_signature = wait_for_new_result(
                prev_count,
                prev_signature,
                chat_pos,
                args.timeout,
                args.copy_mode,
                args.tail_pages,
                drag_start,
                drag_end,
                input_pos,
            )
            if result_type is None:
                print("Timeout waiting for response; retrying.")
                continue

        level = None
        if result_type == "강화 파괴":
            current_level = 0
        else:
            level = extract_level(tail)
            if level is not None:
                current_level = level

        level_text = str(current_level) if current_level is not None else "unknown"
        print(f"[{attempts}] {result_type} (level {level_text})")

        if result_type == "강화 성공" and level is not None and level >= args.target:
            print(f"Reached +{level}. Stopping.")
            break


if __name__ == "__main__":
    main()
