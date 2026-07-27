"""Playwright application assistant — fills forms, never submits."""

from __future__ import annotations

import json
from pathlib import Path

from career_os.core.errors import CareerOSError
from career_os.core.logging import get_logger
from career_os.core.text import write_text

log = get_logger(__name__)


def prepare_session(
    root: Path,
    application_folder: Path,
    headless: bool = False,
) -> Path:
    """Create a Playwright session plan and optionally open the browser.

    Safety: never clicks Submit / Apply final buttons.
    """
    meta_path = application_folder / "meta.json"
    if not meta_path.is_file():
        raise CareerOSError(f"Missing meta.json in {application_folder}")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    url = meta.get("url")
    plan = {
        "url": url,
        "company": meta.get("company"),
        "title": meta.get("title"),
        "resume": meta.get("resume_pdf") or meta.get("resume_tex"),
        "cover_letter": meta.get("cover_pdf") or meta.get("cover_tex"),
        "rules": [
            "Fill known fields from profile when possible",
            "Upload resume and cover letter",
            "NEVER click Submit / Apply / Send",
            "Pause and wait for human approval",
        ],
        "status": "prepared",
    }
    plan_path = write_text(
        application_folder / "playwright_session.json",
        json.dumps(plan, indent=2),
    )

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        log.warning("Playwright not installed. Session plan written to %s", plan_path)
        plan["status"] = "plan_only_missing_playwright"
        write_text(plan_path, json.dumps(plan, indent=2))
        return plan_path

    if not url:
        plan["status"] = "plan_only_missing_url"
        write_text(plan_path, json.dumps(plan, indent=2))
        return plan_path

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        context = browser.new_context()
        page = context.new_page()
        page.goto(url, wait_until="domcontentloaded")
        # Heuristic fills — best effort, never submit
        for selector, value in _candidate_fields(root, meta).items():
            try:
                loc = page.locator(selector).first
                if loc.count() > 0:
                    loc.fill(value)
            except Exception:  # noqa: BLE001
                continue
        resume = meta.get("resume_pdf")
        if resume and Path(resume).is_file():
            for sel in ['input[type="file"]', 'input[name*="resume" i]']:
                try:
                    page.locator(sel).first.set_input_files(resume)
                    break
                except Exception:  # noqa: BLE001
                    continue
        plan["status"] = "browser_opened_waiting_for_human_submit"
        write_text(plan_path, json.dumps(plan, indent=2))
        log.info("Browser opened. Submit manually. Close window when done.")
        page.wait_for_timeout(600000)  # 10 min pause for human
        browser.close()
    return plan_path


def _candidate_fields(root: Path, meta: dict) -> dict[str, str]:
    from career_os.profile.loader import load_master_profile

    profile = load_master_profile(root / "profile" / "master_profile.yaml")
    p = profile.personal
    return {
        'input[name*="email" i]': p.email,
        'input[type="email"]': p.email,
        'input[name*="phone" i]': p.phone or "",
        'input[name*="name" i]': p.full_name,
        'input[name*="first" i]': p.full_name.split()[0],
        'input[name*="last" i]': p.full_name.split()[-1],
    }
