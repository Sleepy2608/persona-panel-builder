#!/usr/bin/env python3
"""Fill public Google Forms in a browser; --submit is required for live sends."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import unicodedata
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

SUPPORTED_TYPES = {"radio", "dropdown", "checkbox", "scale", "grid", "short_text", "paragraph"}
CONFIRMATIONS = ("Your response has been recorded", "Câu trả lời của bạn đã được ghi lại", "Phản hồi của bạn đã được ghi lại")
WAIT_FOR_RESULT_JS = """messages => {
    if (!document.body) return false;
    const text = document.body.innerText.normalize('NFC').toLowerCase();
    return messages.some(message => text.includes(message.toLowerCase())) ||
        location.hostname === 'accounts.google.com' ||
        /sign in to continue|you need permission|đăng nhập để tiếp tục|bạn cần có quyền|verify you are human|unusual traffic|too many requests|xác minh bạn là con người|lưu lượng truy cập bất thường/.test(text) ||
        [...document.querySelectorAll('iframe[src*="recaptcha/api2/bframe"], iframe[title*="challenge" i]')].some(e => e.getBoundingClientRect().width > 0 && e.getBoundingClientRect().height > 0);
}"""


class HardStop(RuntimeError):
    """A login, CAPTCHA or HTTP access/rate-limit gate must not be retried."""


def timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def normalized(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def confirmed_text(text: str) -> bool:
    return any(normalized(message).casefold() in normalized(text).casefold() for message in CONFIRMATIONS)


def css_value(value: Any) -> str:
    # JSON's default \uXXXX escapes are NOT CSS string escapes.
    return json.dumps(str(value), ensure_ascii=False)


def atomic_json(path: Path, data: Any) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    temporary.replace(path)


def atomic_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8") as handle:
        handle.write(content)
        handle.flush()
        os.fsync(handle.fileno())
    temporary.replace(path)


def parse_bool_flag(value: str) -> bool:
    cleaned = str(value).strip().casefold()
    if cleaned in {"true", "1", "yes", "on"}:
        return True
    if cleaned in {"false", "0", "no", "off"}:
        return False
    raise argparse.ArgumentTypeError("Expected true or false")


def safe_slug(text: str, fallback: str = "run") -> str:
    slug = re.sub(r"[^A-Za-z0-9._-]+", "-", str(text).strip()).strip("-.")
    return slug or fallback


def derive_run_name(directory: Path) -> str:
    if directory.name.casefold() in {"browser-run", "browser_run"} and directory.parent.name:
        return safe_slug(directory.parent.name, fallback="default-run")
    return safe_slug(directory.name, fallback="default-run")


def format_size(num_bytes: int | None) -> str:
    if num_bytes is None or num_bytes < 0:
        return "-"
    if num_bytes < 1024:
        return f"{num_bytes} B"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes / (1024 * 1024):.2f} MB"


def update_media_readme(
    media_root: Path,
    *,
    kind: str,
    run_name: str,
    source_url: str,
    mode: str,
    run_dir: Path,
    submissions: list[dict],
) -> Path:
    """Maintain a human-readable README.md log so users can inspect and safely delete old media."""
    media_root.mkdir(parents=True, exist_ok=True)
    readme_path = media_root / "README.md"
    is_video = kind == "videos"
    title = "# Recorded Videos Log" if is_video else "# Captured Screenshots Log"
    media_label = "videos" if is_video else "screenshots"
    cleanup_note = (
        f"> Safe cleanup: You can delete any old `<run-name>/` subfolder or this entire `{media_root.as_posix()}` "
        f"folder at any time to free disk space. Deleting {media_label} does not affect `responses.csv`, "
        f"`responses.json`, `survey-output.xlsx`, or `submission-log.json`."
    )
    field = "video" if is_video else "screenshot"
    size_field = "video_bytes" if is_video else "screenshot_bytes"
    rows = []
    for entry in submissions:
        artifact = entry.get(field)
        if not artifact:
            continue
        ts = entry.get("confirmed_at") or entry.get("finished_at") or entry.get("started_at") or "-"
        sec_count = len(entry.get("sections", []))
        size_str = format_size(entry.get(size_field))
        rows.append(
            f"| {entry.get('attempt', '-')} | `{entry.get('persona_id', '-')}` | `{entry.get('status', '-')}` | "
            f"{sec_count} | `{artifact}` | {size_str} | `{ts}` |"
        )
    if not rows:
        return readme_path

    start_marker = f"<!-- RUN_START:{run_name} -->"
    end_marker = f"<!-- RUN_END:{run_name} -->"
    section_lines = [
        start_marker,
        f"## Run: `{run_name}`",
        "",
        f"- **Updated (UTC):** `{timestamp()}`",
        f"- **Mode:** `{mode}`",
        f"- **Form URL:** `{source_url}`",
        f"- **Run Dir:** `{run_dir.as_posix()}`",
        f"- **Recorded Items:** {len(rows)}",
        "",
        "| Attempt | Persona | Status | Sections | Artifact | Size | Timestamp |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
        *rows,
        end_marker,
    ]
    section_block = "\n".join(section_lines)

    if readme_path.exists():
        existing = readme_path.read_text(encoding="utf-8")
        pattern = re.compile(re.escape(start_marker) + r".*?" + re.escape(end_marker), re.S)
        if pattern.search(existing):
            updated = pattern.sub(lambda _m: section_block, existing)
        else:
            updated = existing.rstrip() + "\n\n" + section_block + "\n"
    else:
        updated = f"{title}\n\n{cleanup_note}\n\n{section_block}\n"

    atomic_text(readme_path, updated)
    return readme_path


@contextmanager
def run_lock(directory: Path):
    """Avoid concurrent invocations duplicating the same run's submissions."""
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "run.lock"
    try:
        handle = path.open("x", encoding="utf-8")
    except FileExistsError as exc:
        raise ValueError(f"Run is locked: {path}. Check for an active process before removing a stale lock.") from exc
    try:
        with handle:
            handle.write(str(os.getpid()))
        yield
    finally:
        path.unlink()


def input_fingerprint(schema: dict, personas: list[dict], responses: list[dict]) -> str:
    # Submission status/timestamps may be synchronized to other artifacts later.
    data = {"schema": schema, "persona_ids": [str(p["id"]) for p in personas],
            "responses": [{"persona_id": r["persona_id"], "answers": r["answers"]} for r in responses]}
    return hashlib.sha256(json.dumps(data, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def load_ledger(path: Path, fingerprint: str, source_url: str) -> dict:
    if not path.exists():
        return {"version": 1, "input_sha256": fingerprint, "source_url": source_url, "submissions": []}
    ledger = json.loads(path.read_text(encoding="utf-8"))
    if ledger.get("version") != 1 or ledger.get("input_sha256") != fingerprint or ledger.get("source_url") != source_url:
        raise ValueError("Run inputs changed or ledger format differs. Preserve the existing ledger; do not restart a submitted panel in a fresh directory.")
    submitted = set()
    for entry in ledger["submissions"]:
        if entry["status"] in {"submitting", "uncertain"}:
            raise ValueError(f"Uncertain submission for {entry['persona_id']}; reconcile saved confirmation evidence before continuing. Never blindly resubmit.")
        if entry["status"] == "blocked":
            raise ValueError("Previous run hit an access or anti-bot gate. Resolve it manually before resuming.")
        if entry["status"] == "submitted":
            pid = entry["persona_id"]
            if pid in submitted or not confirmed_text(entry.get("confirmation_text", "")):
                raise ValueError("Invalid or duplicate confirmed ledger entry; inspect the run manually.")
            submitted.add(pid)
    return ledger


def validate_inputs(schema: dict, personas: list[dict], responses: list[dict]) -> None:
    sections = schema.get("sections", [])
    questions = [q for section in sections for q in section.get("questions", [])]
    ids = [q["question_id"] for q in questions]
    pids = [str(p["id"]) for p in personas]
    rids = [str(r["persona_id"]) for r in responses]
    if not questions or len(set(ids)) != len(ids):
        raise ValueError("Schema must have questions with unique question IDs.")
    if not pids or len(set(pids)) != len(pids) or len(set(rids)) != len(rids) or set(pids) != set(rids):
        raise ValueError("Require exactly one response per unique persona ID.")
    for q in questions:
        if q["type"] not in SUPPORTED_TYPES:
            raise ValueError(f"Unsupported browser type {q['type']}; inspect and fill it with the connected browser instead.")
        if q["type"] == "grid":
            rows = q.get("rows", [])
            labels = [r["text"] for r in rows]
            if not rows or len(set(labels)) != len(labels) or not all(r.get("entry_id") for r in rows):
                raise ValueError(f"Grid {q['question_id']} needs unique row labels and entry IDs; re-parse the form.")
    for response in responses:
        answers = response.get("answers")
        if not isinstance(answers, dict) or set(answers) - set(ids):
            raise ValueError("Answers must use only schema question IDs.")
        for q in questions:
            qid, kind = q["question_id"], q["type"]
            value = answers.get(qid)
            if value is None or value == "" or value == [] or value == {}:
                if q.get("required") or (kind == "grid" and any(r.get("required") for r in q["rows"])):
                    raise ValueError(f"{response['persona_id']} missing required answer {qid}")
                continue
            if kind in {"radio", "dropdown", "scale"} and str(value) not in q.get("options", []):
                raise ValueError(f"Invalid option for {qid}: {value!r}")
            if kind == "checkbox" and (not isinstance(value, list) or not all(isinstance(v, str) for v in value) or len(set(value)) != len(value) or not set(value) <= set(q.get("options", []))):
                raise ValueError(f"Invalid checkbox answers for {qid}")
            if kind in {"short_text", "paragraph"} and not isinstance(value, str):
                raise ValueError(f"Text answer for {qid} must be a string")
            if kind == "grid":
                if not isinstance(value, dict) or set(value) - {r["text"] for r in q["rows"]}:
                    raise ValueError(f"Invalid grid row mapping for {qid}")
                for row in q["rows"]:
                    choice = value.get(row["text"])
                    if choice in (None, ""):
                        if row.get("required", q.get("required", False)):
                            raise ValueError(f"{qid} missing required row {row['text']}")
                    elif not isinstance(choice, str) or choice not in row.get("options", q.get("options", [])):
                        raise ValueError(f"Invalid grid choice for {qid}, row {row['text']}")


def check_gates(page, http_status: int | None = None) -> str:
    if http_status in {401, 403, 429}:
        raise HardStop(f"HTTP {http_status}; no automatic retry")
    body = page.locator("body").inner_text()
    text = normalized(body)
    # The optional 'sign in to save progress' banner is not a mandatory login wall.
    if urlsplit(page.url).hostname == "accounts.google.com" or re.search(r"sign in to continue|you need permission|đăng nhập để tiếp tục|bạn cần có quyền", text, re.I):
        raise HardStop("Mandatory login or permission wall")
    if re.search(r"verify you are human|unusual traffic|too many requests|xác minh bạn là con người|lưu lượng truy cập bất thường", text, re.I):
        raise HardStop("Anti-bot or rate-limit challenge")
    if page.locator('iframe[src*="recaptcha/api2/bframe"]:visible, iframe[title*="challenge" i]:visible').count():
        raise HardStop("Visible CAPTCHA challenge")
    return body


def question_block(page, question: dict):
    heading = page.locator('[role="heading"]').filter(has_text=re.compile("^" + re.escape(question["text"])))
    block = page.locator('[role="listitem"]').filter(has=heading)
    if block.count() != 1:
        raise ValueError(f"Question container missing or ambiguous: {question['question_id']}")
    return block


def fill_question(page, question: dict, value: Any) -> None:
    from playwright.sync_api import expect  # type: ignore[import-not-found]

    block = question_block(page, question)

    def select_radio(container, choice):
        control = container.locator('[role="radio"][data-value=' + css_value(choice) + ']')
        expect(control).to_have_count(1)
        control.click()
        expect(control).to_have_attribute("aria-checked", "true")

    kind = question["type"]
    if kind in {"radio", "scale"}:
        select_radio(block, value)
    elif kind == "checkbox":
        for choice in value:
            control = block.get_by_role("checkbox", name=choice, exact=True)
            control.click()
            expect(control).to_have_attribute("aria-checked", "true")
        expect(block.locator('[role="checkbox"][aria-checked="true"]')).to_have_count(len(value))
    elif kind == "dropdown":
        block.get_by_role("listbox").click()
        # Open-menu clones may be outside the card; never select the hidden copy.
        option = page.locator('[role="option"][data-value=' + css_value(value) + ']:visible')
        expect(option).to_have_count(1)
        option.click()
        expect(block.get_by_role("listbox")).to_have_attribute("aria-expanded", "false")
        expect(page.locator('input[name=' + css_value(question["entry_id"]) + ']')).to_have_value(value)
    elif kind == "grid":
        for row in question["rows"]:
            choice = value.get(row["text"])
            if choice not in (None, ""):
                select_radio(block.get_by_role("radiogroup", name=row["text"], exact=True), choice)
    elif kind in {"short_text", "paragraph"}:
        control = block.get_by_role("textbox")
        control.fill(value)
        expect(control).to_have_value(value)
    else:
        raise ValueError(f"Unsupported browser question type: {kind}")


def button_named(page, names: set[str]):
    buttons = page.get_by_role("button")
    matches = [buttons.nth(i) for i in range(buttons.count())
               if buttons.nth(i).is_visible() and normalized(buttons.nth(i).inner_text()) in names]
    if len(matches) != 1:
        raise ValueError(f"Button missing or ambiguous: {sorted(names)}")
    return matches[0]


def wait_for_confirmation(page, timeout_ms: int = 30000) -> str:
    # During navigation document.body may be null; keep waiting instead of throwing.
    page.wait_for_function(WAIT_FOR_RESULT_JS, arg=list(CONFIRMATIONS), timeout=timeout_ms)
    body = check_gates(page)
    if not confirmed_text(body):
        raise ValueError("No explicit submission confirmation")
    return unicodedata.normalize("NFC", body)


def run_panel(browser, schema: dict, personas: list[dict], responses: list[dict], directory: Path,
              *, submit: bool = False, limit: int | None = None, delay: float = 2.0,
              record_video: bool = True, video_dir: Path | None = None,
              screenshot_dir: Path | None = None) -> dict:
    """Keep input artifacts immutable; submission-log.json is the status authority."""
    validate_inputs(schema, personas, responses)
    if limit is not None and limit < 1:
        raise ValueError("limit must be positive")
    if delay < 0:
        raise ValueError("delay must be nonnegative")
    run_name = derive_run_name(directory)
    video_root = video_dir if video_dir is not None else (directory / "videos")
    screenshot_root = screenshot_dir if screenshot_dir is not None else (directory / "screenshots")
    video_run_dir = video_root / run_name
    screenshot_run_dir = screenshot_root / run_name
    mode_label = "submit" if submit else "preview"

    with run_lock(directory):
        path = directory / "submission-log.json"
        ledger = load_ledger(path, input_fingerprint(schema, personas, responses), schema["source_url"])
        done = {e["persona_id"] for e in ledger["submissions"] if e["status"] == "submitted"}
        # Status from outside this ledger must not be silently discarded on restart.
        marked = {str(p["id"]) for p in personas if p.get("submission_status") == "submitted"}
        marked |= {str(r["persona_id"]) for r in responses if r.get("submission_status") == "submitted"}
        if marked - done:
            raise ValueError("Inputs already contain submitted personas absent from this ledger; reconcile the existing run instead of resending.")
        pending = [r for r in responses if str(r["persona_id"]) not in done]
        batch = pending[:limit]
        if record_video and len(batch) >= 25:
            print(
                f"INFO: Video recording is enabled (--record-video true) for {len(batch)} pending persona(s) -> {video_run_dir}. "
                f"For lighter disk usage on large batches, pass --record-video false to save screenshots only.",
                flush=True,
            )
        for response in batch:
            pid = str(response["persona_id"])
            safe_pid = safe_slug(pid, fallback="persona")
            entry = {
                "persona_id": pid,
                "attempt": len(ledger["submissions"]) + 1,
                "status": "filling",
                "started_at": timestamp(),
                "record_video": bool(record_video),
                "sections": [],
            }
            ledger["submissions"].append(entry)
            atomic_json(path, ledger)
            attempt_tag = f"attempt-{entry['attempt']:04d}-{safe_pid}"
            prefix = directory / f"attempt-{entry['attempt']:04d}"
            context_kwargs: dict[str, Any] = {"viewport": {"width": 1400, "height": 1000}, "locale": "en-US"}
            if record_video:
                video_run_dir.mkdir(parents=True, exist_ok=True)
                context_kwargs["record_video_dir"] = str(video_run_dir)
                context_kwargs["record_video_size"] = {"width": 1280, "height": 720}
            else:
                screenshot_run_dir.mkdir(parents=True, exist_ok=True)
            context = browser.new_context(**context_kwargs)
            page = context.new_page()
            page_video = getattr(page, "video", None) if record_video else None
            page.set_default_timeout(12000)
            statuses = []
            page.on("response", lambda result: statuses.append(result.status) if result.request.is_navigation_request() else None)
            screenshot_saved = False
            try:
                result = page.goto(schema["source_url"], wait_until="domcontentloaded", timeout=60000)
                check_gates(page, result.status if result else None)
                for index, section in enumerate(schema["sections"]):
                    # Section titles are also listitems/headings (level 2), not questions.
                    visible_questions = page.locator('[role="listitem"]:visible').filter(has=page.locator('[role="heading"][aria-level="3"]'))
                    if visible_questions.count() != len(section["questions"]):
                        raise ValueError(f"Visible question count {visible_questions.count()} differs from schema ({len(section['questions'])}) in {section['section_id']}; inspect branching or unsupported questions before sending.")
                    for question in section["questions"]:
                        value = response["answers"].get(question["question_id"])
                        if value is not None and value != "" and value != [] and value != {}:
                            fill_question(page, question, value)
                    check_gates(page)
                    entry["sections"].append({"section_id": section["section_id"], "verified_questions": len(section["questions"])})
                    atomic_json(path, ledger)
                    if index < len(schema["sections"]) - 1:
                        button_named(page, {"Next", "Tiếp"}).click()
                        next_question = schema["sections"][index + 1]["questions"][0]
                        page.locator('[role="heading"]').filter(has_text=re.compile("^" + re.escape(next_question["text"]))).wait_for(state="visible")
                        question_block(page, next_question)
                        check_gates(page, next((s for s in statuses if s in {401, 403, 429}), None))
                    print(f"{pid}: section {index + 1}/{len(schema['sections'])} checked", flush=True)
                if not record_video:
                    screenshot_run_dir.mkdir(parents=True, exist_ok=True)
                    before_shot = screenshot_run_dir / f"{attempt_tag}-before-submit.png"
                    page.screenshot(path=str(before_shot), full_page=True)
                    if not submit:
                        raw_bytes = before_shot.read_bytes()
                        entry.update(
                            screenshot=before_shot.relative_to(screenshot_root).as_posix(),
                            screenshot_bytes=len(raw_bytes),
                            screenshot_sha256=hashlib.sha256(raw_bytes).hexdigest(),
                        )
                        screenshot_saved = True
                if not submit:
                    entry["status"] = "filled_not_submitted"
                    entry["finished_at"] = timestamp()
                    atomic_json(path, ledger)
                    continue
                control = button_named(page, {"Submit", "Gửi"})
                check_gates(page)
                entry.update(status="submitting", submit_clicked_at=timestamp())
                atomic_json(path, ledger)  # Durable BEFORE clicking; a crash cannot trigger a blind retry.
                control.click()
                body = wait_for_confirmation(page)
                entry.update(status="submitted", confirmed_at=timestamp(), confirmation_text=body, confirmation_url=page.url)
                atomic_json(path, ledger)  # Recording success precedes optional screenshot I/O.
                try:
                    Path(str(prefix) + "-confirmation.txt").write_text(body, encoding="utf-8")
                    if not record_video:
                        screenshot_run_dir.mkdir(parents=True, exist_ok=True)
                        screenshot = screenshot_run_dir / f"{attempt_tag}-confirmation.png"
                        page.screenshot(path=str(screenshot), full_page=True)
                        raw_bytes = screenshot.read_bytes()
                        entry.update(
                            screenshot=screenshot.relative_to(screenshot_root).as_posix(),
                            screenshot_bytes=len(raw_bytes),
                            screenshot_sha256=hashlib.sha256(raw_bytes).hexdigest(),
                        )
                        screenshot_saved = True
                except Exception as exc:
                    entry["evidence_warning"] = str(exc)
                atomic_json(path, ledger)
                print(f"{pid}: submitted and confirmed", flush=True)
            except Exception as exc:
                clicked = entry["status"] in {"submitting", "submitted"}
                entry["error"] = str(exc)
                entry["finished_at"] = timestamp()
                if entry["status"] != "submitted":
                    entry["status"] = "uncertain" if clicked else ("blocked" if isinstance(exc, HardStop) else "failed_before_submit")
                # Capture an already-loaded confirmation without clicking Submit again.
                try:
                    body = check_gates(page, next((s for s in statuses if s in {401, 403, 429}), None))
                    entry["observed_url"] = page.url
                    Path(str(prefix) + "-stopped.txt").write_text(body, encoding="utf-8")
                    screenshot_run_dir.mkdir(parents=True, exist_ok=True)
                    screenshot = screenshot_run_dir / f"{attempt_tag}-stopped.png"
                    page.screenshot(path=str(screenshot), full_page=True)
                    raw_bytes = screenshot.read_bytes()
                    entry.update(
                        screenshot=screenshot.relative_to(screenshot_root).as_posix(),
                        screenshot_bytes=len(raw_bytes),
                        screenshot_sha256=hashlib.sha256(raw_bytes).hexdigest(),
                    )
                    screenshot_saved = True
                    if clicked and not isinstance(exc, HardStop) and confirmed_text(body):
                        entry.update(status="submitted", confirmed_at=timestamp(), confirmation_text=body, recovery_note="Confirmed from saved page after a post-click error; no resubmission.")
                except Exception:
                    pass
                atomic_json(path, ledger)
                if entry["status"] != "submitted":
                    raise
                print(f"{pid}: confirmation recovered without resubmitting", flush=True)
            finally:
                context.close()
                if record_video and page_video is not None:
                    try:
                        raw_video = Path(page_video.path())
                        if raw_video.exists():
                            target_video = video_run_dir / f"{attempt_tag}.webm"
                            if raw_video.resolve() != target_video.resolve():
                                raw_video.replace(target_video)
                            entry["video"] = target_video.relative_to(video_root).as_posix()
                            entry["video_bytes"] = target_video.stat().st_size
                            atomic_json(path, ledger)
                            update_media_readme(
                                video_root,
                                kind="videos",
                                run_name=run_name,
                                source_url=schema["source_url"],
                                mode=mode_label,
                                run_dir=directory,
                                submissions=ledger["submissions"],
                            )
                    except Exception as exc:
                        entry["video_warning"] = str(exc)
                        atomic_json(path, ledger)
                if screenshot_saved:
                    try:
                        update_media_readme(
                            screenshot_root,
                            kind="screenshots",
                            run_name=run_name,
                            source_url=schema["source_url"],
                            mode=mode_label,
                            run_dir=directory,
                            submissions=ledger["submissions"],
                        )
                    except Exception as exc:
                        entry["evidence_warning"] = str(exc)
                        atomic_json(path, ledger)
            if submit:
                time.sleep(delay)
        return ledger


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schema", type=Path, required=True)
    parser.add_argument("--panel", type=Path, required=True)
    parser.add_argument("--responses", type=Path, required=True)
    parser.add_argument("--run-dir", type=Path, required=True, help="Reuse this directory when resuming")
    parser.add_argument("--channel", choices=("chrome", "msedge", "chromium"), default="chrome")
    parser.add_argument("--headless", action="store_true")
    parser.add_argument("--submit", action="store_true", help="Send only after the user authorized this URL, panel and count")
    parser.add_argument("--limit", type=int, help="Maximum new personas this invocation")
    parser.add_argument("--delay", type=float, default=2.0, help="Seconds between sequential submissions")
    parser.add_argument(
        "--record-video",
        type=parse_bool_flag,
        default=True,
        metavar="true|false",
        help="Record session videos to --video-dir (true, default) or capture screenshots only to --screenshot-dir (false)",
    )
    parser.add_argument(
        "--video-dir",
        type=Path,
        default=Path("outputs/videos"),
        help="Directory for recorded .webm videos and README.md log (default: outputs/videos)",
    )
    parser.add_argument(
        "--screenshot-dir",
        type=Path,
        default=Path("outputs/screenshots"),
        help="Directory for .png screenshots and README.md log (default: outputs/screenshots)",
    )
    args = parser.parse_args()
    try:
        schema = json.loads(args.schema.read_text(encoding="utf-8"))
        panel = json.loads(args.panel.read_text(encoding="utf-8"))
        data = json.loads(args.responses.read_text(encoding="utf-8"))
        personas = panel if isinstance(panel, list) else panel["personas"]
        responses = data if isinstance(data, list) else data["responses"]
        url = urlsplit(schema.get("source_url", ""))
        if url.scheme != "https" or url.hostname != "docs.google.com" or not url.path.startswith("/forms/") or not url.path.endswith("/viewform"):
            raise ValueError("Use the public Google Forms HTTPS /viewform URL in the schema.")
        validate_inputs(schema, personas, responses)
        # Check an existing run before launching a browser or opening the form.
        load_ledger(args.run_dir / "submission-log.json", input_fingerprint(schema, personas, responses), schema["source_url"])
        from playwright.sync_api import sync_playwright  # type: ignore[import-not-found]
        with sync_playwright() as p:
            options = {"headless": args.headless}
            if args.channel != "chromium":
                options["channel"] = args.channel
            browser = p.chromium.launch(**options)
            try:
                ledger = run_panel(
                    browser,
                    schema,
                    personas,
                    responses,
                    args.run_dir,
                    submit=args.submit,
                    limit=args.limit,
                    delay=args.delay,
                    record_video=args.record_video,
                    video_dir=args.video_dir,
                    screenshot_dir=args.screenshot_dir,
                )
            finally:
                browser.close()
        print(f"Confirmed submissions: {sum(e['status'] == 'submitted' for e in ledger['submissions'])}/{len(personas)}")
        return 0
    except ImportError:
        print("ERROR: Install the optional browser dependency: python -m pip install playwright", file=sys.stderr)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
