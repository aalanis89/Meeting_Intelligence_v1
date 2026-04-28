# Example Person Profile

> Replace with actual name | Goes by: **Preferred Name**

## Basics

| Field | Value |
|-------|-------|
| Title | Job Title |
| Reports to | Manager Name |
| Domain | Primary focus areas, expertise |
| Email | email@company.com |

## Communication Style

Notes on how this person prefers to communicate and work:
- Communication preferences (email vs chat vs in-person)
- Meeting style (structured vs ad-hoc)
- Feedback preferences (direct vs gentle)
- Work style (collaborative vs independent)

## Projects & Responsibilities

Current active projects and areas of ownership:
- Major Project A — role and responsibilities
- Major Project B — role and responsibilities  
- Ongoing responsibility C — what they own

## Coaching Notes

### YYYY-MM-DD
Key observations, wins, challenges, growth opportunities from recent interactions.
- What went well
- Areas for growth
- Action items from coaching conversations

### YYYY-MM-DD
Subsequent coaching notes...

## Active Action Items

[This section will be auto-populated when you run:]
```bash
python .github/skills/meeting-intelligence/scripts/meeting_processor.py store <note> --update-people
```

Action items from meetings with this person will appear here automatically.

---

## 📝 How to Use This Template

1. **Create a file:** `knowledge/people/{first-name}-{last-name}.md`
2. **Fill in basics:** Name, title, role, contact info
3. **Add communication notes:** How they prefer to work
4. **List projects:** What they're working on
5. **Add coaching notes:** Track 1:1 conversations over time
6. **Let the system handle action items:** They'll auto-populate from meetings

## 🔗 Entity Matching

For this person to be recognized in meetings, add their name variants to `meeting_processor.py`:

```python
PEOPLE_ALIASES = {
    "Full Official Name": ["Nickname", "FirstName", "LastName", "Initials"],
}
```

**Example:**
```python
PEOPLE_ALIASES = {
    "Alice Johnson": ["Alice", "AJ", "Johnson", "A Johnson"],
    "Robert Smith": ["Bob", "Rob", "Bobby", "Smith", "R Smith"],
}
```

This allows the system to match "Alice" in meeting notes to "Alice Johnson" in profiles.
