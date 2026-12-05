#!/usr/bin/env python3
"""
Renames granola-api-sync notes from bare-title filenames back to the old
"YYYY-MM-DD-HH-MM-SS-Title.md" convention, using the `created` frontmatter
field. Also renames the matching transcript file and fixes the cross-link
frontmatter fields (`transcript:` in the note, `note:` in the transcript).

Idempotent: files that already match the dated pattern are skipped.
Run with --dry-run to preview changes before writing.
"""
import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

DATE_PREFIX_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-\d{2}-\d{2}-\d{2}-")
CREATED_RE = re.compile(r"^created:\s*(\S+)\s*$", re.MULTILINE)
TRANSCRIPT_LINK_RE = re.compile(r"^transcript:\s*'\[\[(.+?)\]\]'\s*$", re.MULTILINE)
NOTE_LINK_RE = re.compile(r'^note:\s*"\[\[(.+?)\]\]"\s*$', re.MULTILINE)


def parse_created(text: str) -> datetime | None:
    m = CREATED_RE.search(text)
    if not m:
        return None
    raw = m.group(1)
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None


def timestamp_prefix(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d-%H-%M-%S")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--notes-folder", default="Work/Granola")
    ap.add_argument("--transcripts-folder", default="Work/Granola/transcripts")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    vault_root = Path(__file__).resolve().parents[4]  # .../cerebro-work
    notes_dir = vault_root / args.notes_folder
    transcripts_dir = vault_root / args.transcripts_folder

    if not notes_dir.is_dir():
        print(f"Notes folder not found: {notes_dir}", file=sys.stderr)
        return 1

    renamed = 0
    skipped = 0
    unresolved = 0

    for note_path in sorted(notes_dir.glob("*.md")):
        name = note_path.name
        if DATE_PREFIX_RE.match(name):
            skipped += 1
            continue
        if name == "CLAUDE.md":
            continue

        text = note_path.read_text(encoding="utf-8")
        created = parse_created(text)
        if created is None:
            print(f"⚠️  No parseable `created` field, skipping: {name}")
            unresolved += 1
            continue

        old_stem = note_path.stem
        new_stem = f"{timestamp_prefix(created)}-{old_stem}"
        new_note_path = notes_dir / f"{new_stem}.md"

        if new_note_path.exists():
            print(f"⚠️  Target already exists, skipping: {new_note_path.name}")
            unresolved += 1
            continue

        # Update transcript cross-link inside the note, if present
        transcript_link_match = TRANSCRIPT_LINK_RE.search(text)
        old_transcript_path = None
        new_transcript_path = None
        if transcript_link_match:
            old_link = transcript_link_match.group(1)  # e.g. Work/Granola/transcripts/Title-transcript.md
            old_transcript_path = vault_root / old_link
            new_link = old_link.replace(old_stem, new_stem, 1)
            new_transcript_path = vault_root / new_link
            text = text[: transcript_link_match.start()] + f"transcript: '[[{new_link}]]'" + text[transcript_link_match.end():]

        if args.dry_run:
            print(f"[dry-run] {name} -> {new_note_path.name}")
            if old_transcript_path:
                print(f"[dry-run]   {old_transcript_path.name} -> {new_transcript_path.name}")
            renamed += 1
            continue

        note_path.write_text(text, encoding="utf-8")
        note_path.rename(new_note_path)

        if old_transcript_path and old_transcript_path.exists():
            transcript_text = old_transcript_path.read_text(encoding="utf-8")
            note_link_match = NOTE_LINK_RE.search(transcript_text)
            if note_link_match:
                old_note_link = note_link_match.group(1)
                new_note_link = old_note_link.replace(old_stem, new_stem, 1)
                transcript_text = (
                    transcript_text[: note_link_match.start()]
                    + f'note: "[[{new_note_link}]]"'
                    + transcript_text[note_link_match.end():]
                )
            transcript_text = transcript_text.replace(
                f"title: {old_stem} - Transcript",
                f"title: {old_stem} - Transcript",
            )
            old_transcript_path.write_text(transcript_text, encoding="utf-8")
            old_transcript_path.rename(new_transcript_path)

        print(f"✅ {name} -> {new_note_path.name}")
        renamed += 1

    print(f"\nDone. Renamed: {renamed}, already-dated: {skipped}, unresolved: {unresolved}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
