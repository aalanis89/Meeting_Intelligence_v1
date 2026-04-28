# People Profiles & Action Item Tracking — Setup Guide

How to configure the `knowledge/people/` directory to enable automatic action item tracking from meetings.

---

## 🎯 What This Enables

When you run:
```bash
python .github/skills/meeting-intelligence/scripts/meeting_processor.py store <note> --update-people
```

The system will:
1. **Extract action items** from the meeting note
2. **Match owners** to people in your `knowledge/people/` directory
3. **Auto-append** those action items to each person's profile
4. **Build context** for 1:1 prep, coaching, and status tracking

---

## 📁 Directory Structure

```
knowledge/people/
├── alice-johnson.md
├── bob-smith.md
├── carol-white.md
└── {person-slug}.md
```

**Naming convention:** `{first-name}-{last-name}.md` (lowercase, hyphen-separated)

---

## 📄 Person Profile Template

Each person file should follow this structure:

```markdown
# Full Name

> Title | Goes by: **Preferred Name**

## Basics

| Field | Value |
|-------|-------|
| Title | Their Job Title |
| Reports to | Manager Name |
| Domain | Primary focus areas |
| Email | email@company.com |

## Communication Style

Brief notes on how this person prefers to communicate:
- Communication preferences
- Work style notes
- Best practices for 1:1s

## Projects & Responsibilities

Current projects and areas of ownership:
- Project A
- Project B
- Responsibility C

## Coaching Notes

### YYYY-MM-DD
Key observations, wins, growth areas from recent interactions.

## Active Action Items

[This section will be auto-populated by meeting_processor.py]
```

---

## 🔧 Setup Steps

### Step 1: Create People Directory

```bash
mkdir -p knowledge/people
```

### Step 2: Add Person Profiles

Create one `.md` file per team member using the template above.

**Example:** `knowledge/people/alice-johnson.md`

```markdown
# Alice Johnson

> Senior Engineer | Goes by: **Alice**

## Basics

| Field | Value |
|-------|-------|
| Title | Senior Software Engineer |
| Reports to | Your Name |
| Domain | Backend systems, API design |
| Email | alice.johnson@company.com |

## Communication Style

- Direct, prefers written communication
- Appreciates structured agendas for 1:1s
- Responds well to clear technical requirements

## Projects & Responsibilities

- API Gateway Redesign
- Microservices Migration
- Technical mentorship for junior engineers

## Coaching Notes

### 2026-04-15
Strong technical leadership on API Gateway project. Working on delegating more to juniors.

## Active Action Items

[Auto-populated by meeting processor]
```

### Step 3: Configure Name Matching

Edit `.github/skills/meeting-intelligence/scripts/meeting_processor.py` at line ~35:

```python
PEOPLE_ALIASES = {
    "Alice Johnson": ["Alice", "AJ", "Johnson"],
    "Bob Smith": ["Bob", "Bobby", "Smith"],
    "Carol White": ["Carol", "C White"],
    # Add all your team members with common variations
}
```

**Why this matters:** When meeting notes mention "Alice" or "AJ", the system will match it to "Alice Johnson" and update her profile.

---

## 📝 Example Workflow

### 1. Process a Meeting with Action Items

Create meeting note: `knowledge/meetings/notes/2026-04-27_team-sync.md`

```markdown
---
date: 2026-04-27
type: staff
title: Team Sync
attendees: [Alice Johnson, Bob Smith]
---

# Team Sync — 2026-04-27

## Key Takeaways
1. API Gateway deadline moved to May 15

## Action Items
| # | Action | Owner | Due | Status |
|---|--------|-------|-----|--------|
| 1 | Complete auth endpoint tests | Alice | 2026-05-01 | Open |
| 2 | Review API design doc | Bob | 2026-05-03 | Open |
```

### 2. Index with People Updates

```bash
python .github/skills/meeting-intelligence/scripts/meeting_processor.py store knowledge/meetings/notes/2026-04-27_team-sync.md --update-people
```

**Output:**
```
  Stored: 2026-04-27_team-sync.md
  Type:     staff
  People:   2 (Alice Johnson, Bob Smith)
  Actions:  2
  
  Updated profile: alice-johnson.md (1 action(s))
  Updated profile: bob-smith.md (1 action(s))
```

### 3. Check Alice's Profile

`knowledge/people/alice-johnson.md` now contains:

```markdown
# Alice Johnson

> Senior Engineer | Goes by: **Alice**

[... existing content ...]

## Active Action Items

### Meeting Actions — 2026-04-27 (Team Sync)
- [ ] Complete auth endpoint tests (due: 2026-05-01)
```

---

## 🔍 Querying Action Items

### List All of Alice's Action Items

```bash
python .github/skills/meeting-intelligence/scripts/meeting_processor.py list --person "Alice"
```

**Output:**
```
Date         Type            Title                                              Actions
------------------------------------------------------------------------------------------
2026-04-27   staff           Team Sync                                          2

Open Action Items (1):
  - [Alice] Complete auth endpoint tests (from: 2026-04-27_team-sync, due: 2026-05-01)
```

### Before Your 1:1 with Alice

1. **Read her profile:** `knowledge/people/alice-johnson.md`
   - See all active action items from recent meetings
   - Review coaching notes
   - Check current projects

2. **Query her meeting participation:**
   ```bash
   python .github/skills/meeting-intelligence/scripts/meeting_processor.py list --person "Alice"
   ```

3. **Review recent meeting notes** where she's mentioned

**Result:** You're fully prepped with context on what Alice committed to, what's blocking her, and what needs discussion.

---

## 📊 Action Item Lifecycle

```
MEETING
   │
   ├─→ Action item created with owner
   │
   ▼
MEETING NOTE
(knowledge/meetings/notes/)
   │
   ├─→ meeting_processor.py store --update-people
   │
   ▼
PERSON PROFILE
(knowledge/people/{person}.md)
   │
   ├─→ "## Active Action Items" section auto-updated
   │
   ▼
1:1 PREP
   │
   ├─→ Review person's profile before meeting
   ├─→ Discuss open actions
   ├─→ Mark completed items
   │
   ▼
NEXT MEETING NOTE
   │
   └─→ Update action status: Open → Done
```

---

## 🎨 Customization Options

### Option 1: Manual Action Item Management

Don't use `--update-people` flag. Manually track action items in meeting notes only.

**Pro:** Simpler workflow  
**Con:** No automatic 1:1 prep context

### Option 2: Auto-Update People Profiles (Recommended)

Always use `--update-people` when storing notes.

**Pro:** Action items automatically flow to person profiles  
**Con:** People files get longer over time (need periodic cleanup)

### Option 3: Hybrid

Use `--update-people` only for strategic meetings (1:1s, project status).

---

## 🧹 Maintenance

### Periodically Clean Up Completed Actions

Edit person profiles and remove/archive completed action items:

```markdown
## Active Action Items

### Meeting Actions — 2026-04-27 (Team Sync)
- [x] Complete auth endpoint tests (due: 2026-05-01) ← DONE, can archive

### Meeting Actions — 2026-05-01 (Planning)
- [ ] Design new feature (due: 2026-05-10) ← Still open
```

Move completed items to a "## Completed Actions" section or delete them.

### Rebuild Index if Needed

If the index gets out of sync, rebuild from scratch:

```bash
# Delete existing index
rm knowledge/meetings/_index.json

# Re-process all notes
for note in knowledge/meetings/notes/*.md; do
    python .github/skills/meeting-intelligence/scripts/meeting_processor.py store "$note"
done
```

---

## 🚀 Advanced: DiSC Profiles & Communication Preferences

Enhance person profiles with communication style notes:

```markdown
## Communication Style

- **DiSC Style:** DC (Dominance/Conscientiousness)
- **Motivators:** Results, efficiency, clear expectations
- **Stressors:** Ambiguity, slow decision-making, redundant meetings
- **Best practices:**
  - Lead with outcomes and timelines
  - Be direct and concise
  - Provide data to support recommendations
```

This helps you tailor 1:1s and coaching to each person's style.

---

## 📋 Checklist: People Directory Setup

- [ ] Create `knowledge/people/` directory
- [ ] Create one `.md` file per team member (use template)
- [ ] Add basic info (title, role, email, reports to)
- [ ] Update `PEOPLE_ALIASES` in `meeting_processor.py`
- [ ] Test with a sample meeting note
- [ ] Run `meeting_processor.py store --update-people`
- [ ] Verify action items appear in person profiles
- [ ] Query with `meeting_processor.py list --person "Name"`

---

## 🆘 Troubleshooting

### "Person not found" when storing notes

**Cause:** Name in action item doesn't match `PEOPLE_ALIASES`

**Fix:** Add the alias to `meeting_processor.py`:
```python
PEOPLE_ALIASES = {
    "Alice Johnson": ["Alice", "AJ", "A Johnson"],  # ← Add all variations
}
```

### Action items not appearing in profiles

**Cause:** File name doesn't match expected slug

**Fix:** Ensure file is named `{first-name}-{last-name}.md` (lowercase, hyphen-separated)

### Duplicate action items in profiles

**Cause:** Re-running `store --update-people` on the same note

**Fix:** Each run appends. Edit the profile to remove duplicates, or don't re-run with `--update-people`.

---

## 🎯 Success Criteria

You'll know the people directory is working when:

✅ Meeting action items automatically appear in person profiles  
✅ You can query any person's open actions with one command  
✅ 1:1 prep takes <5 minutes (just read their profile)  
✅ You have full context on commitments across all meetings  
✅ Team members can self-serve to check their own action items  

---

**Ready to set up your people directory! 🚀**

