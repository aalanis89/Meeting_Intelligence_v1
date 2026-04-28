"""
teams_transcript.py — Scrape Teams meeting transcripts from SharePoint Stream

Uses Playwright with a persistent browser context. First run opens a browser
for you to sign in; cookies persist so subsequent runs are fully automatic.

Usage:
    python teams_transcript.py "<stream_or_recap_url>"
    python teams_transcript.py "<url>" --output docs/transcripts/
    python teams_transcript.py --clear-session          # reset browser cookies

No Graph API. No manual VTT download. Reads the transcript directly from the
browser DOM and saves a structured markdown file.
"""

import argparse
import json
import re
import sys
import time
from collections import Counter
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote, urlparse, parse_qs

SCRIPT_DIR = Path(__file__).resolve().parent
BROWSER_STATE = SCRIPT_DIR.parent / ".browser_state"
DEFAULT_OUTPUT = SCRIPT_DIR.parents[1] / "docs" / "transcripts"


# ── Transcript Extraction ───────────────────────────────────────────────────

def extract_transcript(page) -> list[dict]:
    """Extract transcript entries from the page DOM.

    Uses scrolling + text extraction from the transcript panel.
    The Stream transcript panel uses virtual scrolling, so we must:
      1. Find the scrollable transcript container
      2. Scroll through it incrementally, collecting text at each position
      3. Parse the accumulated text into speaker turns
    """

    # ── Step 1: Wait for transcript panel to fully load ──────────────────
    # The panel content loads asynchronously after the tab is clicked
    print("  Waiting for transcript content to load...")
    page.wait_for_timeout(4000)

    # ── Step 2: Find scrollable transcript container ─────────────────────
    # Use JavaScript to dynamically find the scrollable element that
    # contains transcript text — the class names change across deployments
    container = page.evaluate_handle("""() => {
        const all = document.querySelectorAll('div, section, aside, ul');
        let best = null;
        let bestRatio = 0;
        for (const el of all) {
            if (el.scrollHeight > el.clientHeight + 50 && el.clientHeight > 100) {
                const text = el.innerText || '';
                // Must contain timestamp patterns typical of transcripts
                if ((text.includes('minute') || text.includes('second')) && text.length > 500) {
                    const ratio = el.scrollHeight / Math.max(el.clientHeight, 1);
                    if (ratio > bestRatio) {
                        bestRatio = ratio;
                        best = el;
                    }
                }
            }
        }
        return best;
    }""")

    # Check if we got a valid element (not null)
    is_null = container.evaluate("el => el === null")
    if not is_null:
        scroll_h = container.evaluate("el => el.scrollHeight")
        client_h = container.evaluate("el => el.clientHeight")
        print(f"  Found transcript container via JS (scroll={scroll_h}, client={client_h})")
        all_text = _scroll_and_collect_handle(page, container)
    else:
        # Fallback: try CSS selectors
        found = None
        for sel in container_selectors:
            elements = page.query_selector_all(sel)
            for el in elements:
                scroll_h = el.evaluate("e => e.scrollHeight")
                client_h = el.evaluate("e => e.clientHeight")
                if scroll_h > 50 and client_h > 0:
                    found = el
                    print(f"  Transcript container via CSS: {sel} (scroll={scroll_h}, client={client_h})")
                    break
            if found:
                break

        if found:
            all_text = _scroll_and_collect(page, found)
        else:
            print("  No transcript container found — using full page text")
            all_text = _scroll_and_collect_page(page)

    # ── Step 4: Parse collected text ────────────────────────────────────
    entries = _parse_stream_transcript(all_text)
    if entries:
        print(f"  Parsed {len(entries)} speaker turns ({sum(len(e['text'].split()) for e in entries):,} words)")

    return entries


def _scroll_and_collect(page, container, max_scrolls=200) -> str:
    """Incrementally scroll through a container, collecting text."""
    return _scroll_element(page, container, max_scrolls)


def _scroll_and_collect_handle(page, handle, max_scrolls=200) -> str:
    """Incrementally scroll a JSHandle element, collecting text."""
    return _scroll_element(page, handle, max_scrolls)


def _scroll_element(page, el, max_scrolls=200) -> str:
    """Incrementally scroll through a transcript panel, collecting text.

    Works with both Playwright ElementHandle and JSHandle.
    """
    collected_lines = []
    seen = set()

    el.evaluate("el => el.scrollTop = 0")
    page.wait_for_timeout(500)

    scroll_height = el.evaluate("el => el.scrollHeight")
    client_height = el.evaluate("el => el.clientHeight")
    step = max(client_height - 50, 100)  # overlap slightly
    pos = 0

    for i in range(max_scrolls):
        # Grab current visible text
        text = el.evaluate("el => el.innerText")
        for line in text.split("\n"):
            line = line.strip()
            if line and line not in seen:
                seen.add(line)
                collected_lines.append(line)

        # Scroll down
        pos += step
        el.evaluate(f"(el) => el.scrollTop = {pos}")
        page.wait_for_timeout(350)

        # Check if we've reached the bottom
        new_scroll_top = el.evaluate("el => el.scrollTop")
        new_scroll_height = el.evaluate("el => el.scrollHeight")
        if new_scroll_top + client_height >= new_scroll_height - 10:
            # One final grab at the bottom
            text = el.evaluate("el => el.innerText")
            for line in text.split("\n"):
                line = line.strip()
                if line and line not in seen:
                    seen.add(line)
                    collected_lines.append(line)
            break

        # Update scroll height (it can change as content loads)
        scroll_height = new_scroll_height

    print(f"  Scrolled {i+1} times, collected {len(collected_lines)} unique lines")
    return "\n".join(collected_lines)


def _scroll_and_collect_page(page, max_scrolls=300) -> str:
    """Fallback: scroll the entire page and collect visible text.

    Used when we can't find a dedicated scrollable transcript container.
    The Stream page shows transcript in a side panel that may just be
    part of the main page scroll.
    """
    collected_lines = []
    seen = set()

    # Find scrollable panel — could be the right-side panel
    # Try to find any element that looks like a side panel
    panel_selectors = [
        '[class*="side-panel"]',
        '[class*="sidePanel"]',
        '[class*="rightPanel"]',
        '[class*="detailsPanel"]',
        'aside',
        '#transcript-panel',
    ]

    scroll_target = None
    for sel in panel_selectors:
        el = page.query_selector(sel)
        if el:
            sh = el.evaluate("e => e.scrollHeight")
            ch = el.evaluate("e => e.clientHeight")
            if sh > ch + 50:
                scroll_target = el
                print(f"  Found scrollable panel: {sel} (scroll={sh}, client={ch})")
                break

    if not scroll_target:
        # Last resort: scroll document body
        print("  Scrolling document body")
        body_text = page.evaluate("() => document.body.innerText")
        return body_text

    scroll_target.evaluate("el => el.scrollTop = 0")
    page.wait_for_timeout(500)

    client_h = scroll_target.evaluate("el => el.clientHeight")
    step = max(client_h - 50, 100)
    pos = 0

    for i in range(max_scrolls):
        text = scroll_target.evaluate("el => el.innerText")
        for line in text.split("\n"):
            line = line.strip()
            if line and line not in seen:
                seen.add(line)
                collected_lines.append(line)

        pos += step
        scroll_target.evaluate(f"el => el.scrollTop = {pos}")
        page.wait_for_timeout(350)

        new_top = scroll_target.evaluate("el => el.scrollTop")
        new_sh = scroll_target.evaluate("el => el.scrollHeight")
        if new_top + client_h >= new_sh - 10:
            text = scroll_target.evaluate("el => el.innerText")
            for line in text.split("\n"):
                line = line.strip()
                if line and line not in seen:
                    seen.add(line)
                    collected_lines.append(line)
            break

    print(f"  Scrolled {i+1} times, collected {len(collected_lines)} unique lines")
    return "\n".join(collected_lines)


def _parse_stream_transcript(text: str) -> list[dict]:
    """Parse transcript text from SharePoint Stream page.

    The Stream transcript has this format for each turn:
        Speaker Name                          (standalone line = new speaker block)
        N minutes N seconds                   (human-readable timestamp)
        M:SS                                  (compact timestamp)
        Speaker Name N minutes N seconds      (speaker + timestamp on one line)
        Actual transcript text here.           (one or more text lines)

    Conference room speakers show as e.g. "AZ-HQ-2E-004-Conference".
    """
    entries = []
    lines = text.split("\n")

    # Patterns
    # Matches: "Harford, Marissa 4 minutes 17 seconds" or "AZ-HQ-2E-004-Conference 2 minutes 1 second"
    speaker_with_ts = re.compile(
        r'^([A-Za-z][A-Za-z0-9\s,.\'\-]+?)\s+'
        r'(\d+\s+(?:hour|minute|second)s?(?:\s+\d+\s+(?:hour|minute|second)s?)*)\s*$'
    )

    # Matches standalone speaker line: "Harford, Marissa" or "AZ-HQ-2E-004-Conference"
    speaker_only = re.compile(
        r'^([A-Za-z][A-Za-z0-9\s,.\'\-]{2,}?)\s*$'
    )

    # Matches compact timestamp: "1:48" or "3:39" or "1:02:15"
    compact_ts = re.compile(r'^(\d{1,2}:\d{2}(?::\d{2})?)\s*$')

    # Matches human-readable timestamp: "4 minutes 17 seconds" or "2 minutes"
    human_ts = re.compile(
        r'^(\d+\s+(?:hour|minute|second)s?(?:\s+\d+\s+(?:hour|minute|second)s?)*)\s*$'
    )

    # Lines that are UI noise, not transcript content
    noise_words = {
        'Transcript', 'Close', 'Download', 'Copilot', 'Notes', 'Comments',
        'Analytics', 'Paused', 'Playing', 'Upload', 'Playlist', 'Teams',
        'Share', 'Read transcript', 'AI-generated content may be incorrect',
        'DH', 'No label',
    }

    current_speaker = None
    current_ts = ""
    current_text = []
    i = 0

    def _flush():
        nonlocal current_speaker, current_ts, current_text
        if current_speaker and current_text:
            combined = " ".join(current_text).strip()
            if combined and len(combined) > 1:
                entries.append({
                    "speaker": current_speaker,
                    "timestamp": current_ts,
                    "text": combined,
                })
        current_text = []

    while i < len(lines):
        line = lines[i].strip()
        i += 1

        # Skip empty / noise
        if not line or line in noise_words:
            continue
        if line.startswith("You don't have permission"):
            continue
        if line.startswith("Transcript. Use arrow"):
            continue
        if line.startswith("Use left and right arrow"):
            continue

        # Check: speaker + timestamp on same line
        m = speaker_with_ts.match(line)
        if m:
            name_candidate = m.group(1).strip()
            ts_candidate = m.group(2).strip()

            # Verify this looks like a real speaker, not transcript text
            # Real speakers: "Harford, Marissa", "AZ-HQ-2E-004-Conference"
            if len(name_candidate) < 60:
                _flush()
                current_speaker = name_candidate
                current_ts = ts_candidate
                continue

        # Check: compact timestamp (skip — it's a duplicate of the human one)
        if compact_ts.match(line):
            continue

        # Check: human-readable timestamp only (standalone)
        if human_ts.match(line):
            continue

        # Check: standalone speaker name
        # This appears as a line just before a timestamp block
        # Only treat as speaker if the NEXT meaningful line is a timestamp
        if speaker_only.match(line):
            # Peek ahead: is the next non-empty line a timestamp?
            j = i
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines):
                next_line = lines[j].strip()
                if human_ts.match(next_line) or compact_ts.match(next_line):
                    _flush()
                    current_speaker = line.strip()
                    continue
            # If not followed by timestamp, treat as text

        # Otherwise it's transcript text
        if current_speaker:
            current_text.append(line)

    _flush()
    return _merge_consecutive(entries)


def _merge_consecutive(entries: list[dict]) -> list[dict]:
    """Merge consecutive same-speaker entries."""
    if not entries:
        return entries
    merged = [entries[0].copy()]
    for e in entries[1:]:
        if e["speaker"] == merged[-1]["speaker"]:
            merged[-1]["text"] += " " + e["text"]
        else:
            merged.append(e.copy())
    return merged


# ── Output ──────────────────────────────────────────────────────────────────

def to_markdown(entries: list[dict], meeting_name: str) -> str:
    """Convert transcript entries to readable markdown."""
    speakers = sorted(set(e["speaker"] for e in entries))
    total_words = sum(len(e["text"].split()) for e in entries)

    lines = [
        f"# {meeting_name}",
        "",
        f"> Extracted: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"> Speakers ({len(speakers)}): {', '.join(speakers)}",
        f"> Turns: {len(entries)}",
        f"> Words: {total_words:,}",
        "",
        "---",
        "",
        "## Speaker Stats",
        "",
        "| Speaker | Turns | Words | % |",
        "|---------|-------|-------|---|",
    ]

    turn_counts = Counter(e["speaker"] for e in entries)
    word_counts = Counter()
    for e in entries:
        word_counts[e["speaker"]] += len(e["text"].split())

    for speaker, turns in turn_counts.most_common():
        words = word_counts[speaker]
        pct = (words / total_words * 100) if total_words else 0
        lines.append(f"| {speaker} | {turns} | {words:,} | {pct:.0f}% |")

    lines.extend(["", "---", ""])

    last_speaker = None
    for e in entries:
        if e["speaker"] != last_speaker:
            ts = f" [{e['timestamp']}]" if e["timestamp"] else ""
            lines.append(f"\n**{e['speaker']}**{ts}:")
            lines.append(e["text"])
            last_speaker = e["speaker"]
        else:
            lines.append(e["text"])

    return "\n".join(lines)


# ── Meeting Name Extraction ─────────────────────────────────────────────────

def extract_meeting_name(url: str) -> str:
    """Derive meeting name from URL."""
    decoded = unquote(url)

    # Stream URL: filename in path
    match = re.search(r"/([^/]+?)(?:-\d{8}_\d+UTC)?(?:-Meeting Recording)?\.mp4", decoded)
    if match:
        name = match.group(1).strip()
        name = name.replace(" (recorded)", "").replace("+", " ")
        return name

    # Recap URL: check fileUrl param
    parsed = urlparse(url)
    params = parse_qs(parsed.query)
    if "fileUrl" in params:
        return extract_meeting_name(params["fileUrl"][0])

    return "Teams Meeting"


# ── Browser Automation ──────────────────────────────────────────────────────

def _wait_for_auth(page, timeout_s=120):
    """Wait for authentication to complete.

    On first run, user signs in visually. Cookies persist for future runs.
    """
    start = time.time()

    while time.time() - start < timeout_s:
        url = page.url.lower()

        if any(x in url for x in ["login.microsoftonline", "login.live", "adfs"]):
            elapsed = int(time.time() - start)
            if elapsed % 10 == 0:
                print(f"  Waiting for sign-in... ({elapsed}s)")
            page.wait_for_timeout(2000)
            continue

        if "sharepoint.com" in url or "teams.microsoft.com" in url:
            page.wait_for_timeout(3000)
            print(f"  Authenticated")
            return True

        page.wait_for_timeout(2000)

    print("  WARNING: Auth wait timed out")
    return False


def _open_transcript_panel(page):
    """Find and click the transcript tab/button."""
    selectors = [
        'button:has-text("Transcript")',
        '[aria-label*="ranscript"]',
        '[data-tid="transcript-tab"]',
        '[role="tab"]:has-text("Transcript")',
        'button[name="Transcript"]',
        'button:has-text("transcript")',
    ]

    for sel in selectors:
        try:
            el = page.query_selector(sel)
            if el and el.is_visible():
                print(f"  Clicking transcript button: {sel}")
                el.click()
                page.wait_for_timeout(2000)
                return True
        except Exception:
            continue

    print("  No transcript button found — panel may already be visible")
    return False


def run_extraction(url: str, output_dir: Path, headed: bool = True) -> Path | None:
    """Full extraction pipeline."""
    from playwright.sync_api import sync_playwright

    meeting_name = extract_meeting_name(url)
    print(f"  Meeting: {meeting_name}")

    BROWSER_STATE.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        # Try Edge first (better M365 compat), fall back to Chromium
        try:
            context = p.chromium.launch_persistent_context(
                user_data_dir=str(BROWSER_STATE),
                headless=not headed,
                channel="msedge",
                args=["--disable-blink-features=AutomationControlled", "--no-sandbox"],
                viewport={"width": 1400, "height": 900},
                ignore_https_errors=True,
            )
        except Exception:
            print("  Edge not found, using Chromium...")
            context = p.chromium.launch_persistent_context(
                user_data_dir=str(BROWSER_STATE),
                headless=not headed,
                args=["--disable-blink-features=AutomationControlled", "--no-sandbox"],
                viewport={"width": 1400, "height": 900},
                ignore_https_errors=True,
            )

        page = context.pages[0] if context.pages else context.new_page()

        print(f"\n  Navigating...")
        page.goto(url, wait_until="domcontentloaded", timeout=60000)

        print(f"  Waiting for page...")
        _wait_for_auth(page)

        page.wait_for_timeout(3000)

        print(f"\n  Looking for transcript...")
        _open_transcript_panel(page)

        page.wait_for_timeout(3000)

        # Debug screenshot
        ss_path = output_dir / "_debug_screenshot.png"
        page.screenshot(path=str(ss_path))
        print(f"  Screenshot: {ss_path}")

        # Use JavaScript to find the scrollable transcript container
        # The Stream page renders transcript in a scrollable div panel
        scroll_info = page.evaluate("""() => {
            // Find all elements, check which ones are scrollable and contain transcript text
            const candidates = [];
            const all = document.querySelectorAll('div, section, aside, ul');
            for (const el of all) {
                if (el.scrollHeight > el.clientHeight + 50 && el.clientHeight > 100) {
                    const text = el.innerText || '';
                    if (text.includes('minute') || text.includes('second')) {
                        candidates.push({
                            tag: el.tagName,
                            className: (el.className || '').substring(0, 100),
                            id: el.id || '',
                            scrollHeight: el.scrollHeight,
                            clientHeight: el.clientHeight,
                            textLen: text.length,
                            selector: el.id ? '#' + el.id : (el.className ? '.' + el.className.split(' ')[0] : el.tagName),
                        });
                    }
                }
            }
            return candidates;
        }""")

        print(f"  Scrollable candidates with transcript text: {len(scroll_info)}")
        for c in scroll_info[:5]:
            print(f"    {c['tag']} class={c['className'][:50]} scroll={c['scrollHeight']} client={c['clientHeight']} text={c['textLen']}")

        entries = extract_transcript(page)

        # Always save debug files for iteration
        text_dump = output_dir / "_debug_text.txt"
        visible = page.evaluate("() => document.body.innerText")
        text_dump.write_text(visible[:500_000], encoding="utf-8")

        if not entries:
            html_dump = output_dir / "_debug_page.html"
            html_content = page.content()
            html_dump.write_text(html_content[:500_000], encoding="utf-8")
            print(f"  Debug files saved to {output_dir}")

        context.close()

    if not entries:
        print("\n  ERROR: Could not extract transcript.")
        print("  Check _debug_screenshot.png, _debug_page.html, and _debug_text.txt")
        print("  These files will help us adjust the selectors.")
        return None

    # Save
    md_content = to_markdown(entries, meeting_name)
    safe_name = re.sub(r'[<>:"/\\|?*]', '_', meeting_name)[:80]
    md_path = output_dir / f"{safe_name}.md"
    md_path.write_text(md_content, encoding="utf-8")

    speakers = sorted(set(e["speaker"] for e in entries))
    total_words = sum(len(e["text"].split()) for e in entries)
    print(f"\n  Saved: {md_path}")
    print(f"  Speakers: {len(speakers)}")
    print(f"  Turns: {len(entries)}")
    print(f"  Words: {total_words:,}")

    return md_path


# ── Main ────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Scrape Teams meeting transcripts from SharePoint Stream"
    )
    parser.add_argument("url", nargs="?", help="Stream or Teams recap URL")
    parser.add_argument("--output", "-o", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--headless", action="store_true",
                        help="Run headless (only after first auth run)")
    parser.add_argument("--clear-session", action="store_true",
                        help="Clear browser cookies and re-authenticate")
    args = parser.parse_args()

    if args.clear_session:
        import shutil
        if BROWSER_STATE.exists():
            shutil.rmtree(BROWSER_STATE)
            print("Browser session cleared.")
        if not args.url:
            return

    if not args.url:
        parser.error("URL is required (unless using --clear-session)")

    print("=" * 60)
    print("Teams Transcript Scraper")
    print("=" * 60)

    result = run_extraction(
        url=args.url,
        output_dir=args.output.resolve(),
        headed=not args.headless,
    )

    if result:
        print(f"\nDone.")
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
