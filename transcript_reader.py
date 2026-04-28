"""
transcript_reader.py — Parse Teams meeting transcript VTT files into readable markdown

No API required. Download the .vtt transcript from Teams recap page, then run
this script to convert it into a structured, readable markdown file.

Usage:
    python transcript_reader.py path/to/transcript.vtt
    python transcript_reader.py path/to/transcript.vtt --output docs/transcripts/
    python transcript_reader.py docs/transcripts/                    # process all .vtt in folder
    python transcript_reader.py docs/transcripts/ --summarize        # also print speaker stats

How to get the .vtt file:
    1. Open the Teams meeting recap link
    2. Click the "Transcript" tab
    3. Click the download icon (arrow down) → saves a .vtt file
    4. Drop it into docs/transcripts/ and run this script
"""

import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_OUTPUT = SCRIPT_DIR.parents[1] / "docs" / "transcripts"


# ── VTT Parsing ─────────────────────────────────────────────────────────────

def parse_vtt(text: str) -> list[dict]:
    """Parse WebVTT transcript into list of {start, end, speaker, text}."""
    lines = text.split("\n")
    entries = []
    current_start = ""
    current_end = ""

    for line in lines:
        line = line.strip()

        # Timestamp: 00:00:05.000 --> 00:00:10.000
        if "-->" in line:
            parts = line.split("-->")
            current_start = parts[0].strip()
            current_end = parts[1].strip()
            continue

        # Speaker tag: <v Speaker Name>text</v>
        if line.startswith("<v "):
            match = re.match(r"<v\s+([^>]+)>(.+?)(?:</v>)?$", line)
            if match:
                speaker = match.group(1).strip()
                text_content = re.sub(r"</v>$", "", match.group(2).strip())

                # Merge with previous if same speaker, within ~5s
                if entries and entries[-1]["speaker"] == speaker:
                    entries[-1]["text"] += " " + text_content
                    entries[-1]["end"] = current_end
                else:
                    entries.append({
                        "start": current_start,
                        "end": current_end,
                        "speaker": speaker,
                        "text": text_content,
                    })
            continue

        # Continuation text (no speaker tag)
        if line and not line.startswith("WEBVTT") and not line.startswith("NOTE") and not re.match(r"^\d+$", line):
            if entries:
                entries[-1]["text"] += " " + line

    return entries


def _ts_to_seconds(ts: str) -> float:
    """Convert HH:MM:SS.mmm to seconds."""
    try:
        parts = ts.replace(",", ".").split(":")
        if len(parts) == 3:
            return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
        elif len(parts) == 2:
            return int(parts[0]) * 60 + float(parts[1])
    except (ValueError, IndexError):
        pass
    return 0.0


# ── Output Formatting ───────────────────────────────────────────────────────

def to_readable_markdown(entries: list[dict], meeting_name: str) -> str:
    """Convert parsed entries to a readable speaker-turn markdown document."""
    speakers = sorted(set(e["speaker"] for e in entries))

    # Calculate duration
    if entries:
        start_s = _ts_to_seconds(entries[0]["start"])
        end_s = _ts_to_seconds(entries[-1]["end"])
        duration_min = int((end_s - start_s) / 60)
    else:
        duration_min = 0

    # Header
    lines = [
        f"# {meeting_name}",
        "",
        f"> Processed: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"> Duration: ~{duration_min} minutes",
        f"> Speakers ({len(speakers)}): {', '.join(speakers)}",
        f"> Turns: {len(entries)}",
        "",
        "---",
        "",
    ]

    # Speaker turns
    last_speaker = None
    for e in entries:
        if e["speaker"] != last_speaker:
            ts = e["start"].split(".")[0]  # trim ms
            lines.append(f"\n**{e['speaker']}** [{ts}]:")
            lines.append(e["text"])
            last_speaker = e["speaker"]
        else:
            lines.append(e["text"])

    return "\n".join(lines)


def speaker_stats(entries: list[dict]) -> str:
    """Generate speaker participation stats."""
    from collections import Counter

    turn_counts = Counter(e["speaker"] for e in entries)
    word_counts = Counter()
    time_per_speaker = Counter()

    for e in entries:
        words = len(e["text"].split())
        word_counts[e["speaker"]] += words
        dur = _ts_to_seconds(e["end"]) - _ts_to_seconds(e["start"])
        time_per_speaker[e["speaker"]] += max(dur, 0)

    total_words = sum(word_counts.values())
    lines = [
        "\n## Speaker Stats\n",
        "| Speaker | Turns | Words | % of Words | Est. Time |",
        "|---------|-------|-------|------------|-----------|",
    ]
    for speaker, turns in turn_counts.most_common():
        words = word_counts[speaker]
        pct = (words / total_words * 100) if total_words else 0
        mins = int(time_per_speaker[speaker] / 60)
        lines.append(f"| {speaker} | {turns} | {words:,} | {pct:.0f}% | ~{mins}m |")

    return "\n".join(lines)


# ── Main ────────────────────────────────────────────────────────────────────

def process_file(vtt_path: Path, output_dir: Path, summarize: bool = False) -> Path | None:
    """Process a single .vtt file. Returns output path or None on failure."""
    print(f"\n  Processing: {vtt_path.name}")

    try:
        text = vtt_path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        text = vtt_path.read_text(encoding="utf-8", errors="replace")

    entries = parse_vtt(text)
    if not entries:
        print(f"  WARNING: No speaker entries found in {vtt_path.name}")
        return None

    # Derive meeting name from filename
    name = vtt_path.stem
    # Clean up Teams naming conventions
    name = re.sub(r"-\d{8}_\d+UTC$", "", name)
    name = name.replace(" (recorded)", "").replace("_", " ").strip()

    md_content = to_readable_markdown(entries, name)
    if summarize:
        md_content += speaker_stats(entries)

    output_dir.mkdir(parents=True, exist_ok=True)
    md_path = output_dir / f"{vtt_path.stem}.md"
    md_path.write_text(md_content, encoding="utf-8")

    speakers = sorted(set(e["speaker"] for e in entries))
    total_words = sum(len(e["text"].split()) for e in entries)
    print(f"  Output:     {md_path}")
    print(f"  Speakers:   {len(speakers)} ({', '.join(speakers[:5])}{'...' if len(speakers) > 5 else ''})")
    print(f"  Turns:      {len(entries)}")
    print(f"  Words:      {total_words:,}")

    return md_path


def main():
    parser = argparse.ArgumentParser(
        description="Convert Teams .vtt transcripts to readable markdown"
    )
    parser.add_argument(
        "path", type=Path,
        help="Path to a .vtt file or a folder containing .vtt files",
    )
    parser.add_argument(
        "--output", "-o", type=Path, default=None,
        help="Output directory (default: same folder as input)",
    )
    parser.add_argument(
        "--summarize", "-s", action="store_true",
        help="Include speaker participation stats",
    )
    args = parser.parse_args()

    target = args.path.resolve()
    if target.is_file():
        vtt_files = [target]
    elif target.is_dir():
        vtt_files = sorted(target.glob("*.vtt"))
    else:
        print(f"ERROR: {target} not found", file=sys.stderr)
        sys.exit(1)

    if not vtt_files:
        print(f"No .vtt files found in {target}")
        sys.exit(0)

    output_dir = args.output.resolve() if args.output else vtt_files[0].parent

    print("=" * 60)
    print("Teams Transcript Reader")
    print("=" * 60)
    print(f"  Files: {len(vtt_files)}")
    print(f"  Output: {output_dir}")

    processed = 0
    for vtt in vtt_files:
        result = process_file(vtt, output_dir, summarize=args.summarize)
        if result:
            processed += 1

    print(f"\nDone. Processed {processed}/{len(vtt_files)} files.")


if __name__ == "__main__":
    main()
