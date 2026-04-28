---
date: 2026-04-27
type: 1on1
title: 1:1 with Team Member Name
attendees: [Your Name, Team Member Name]
---

# 1:1 — Team Member Name | 2026-04-27

## Discussion Topics

### **Topic 1: Project or Area of Focus**
- **Status:** Current state or update
- **Context:** Background information
- **Key points:** 
  - Point 1
  - Point 2
- **Next steps:** What happens next

### **Topic 2: Another Discussion Area**
- **Issue/Opportunity:** What we discussed
- **Decision:** Any decisions made
- **Action:** What needs to happen

## Action Items
- [ ] **Your Name**: Action you committed to (due: YYYY-MM-DD)
- [ ] **Team Member**: Action they committed to (due: YYYY-MM-DD)

## Notes
- Additional observations
- Context for future reference
- Things to remember

## Follow-up for Next 1:1
- Items to revisit
- Topics to discuss
- Check-ins on progress

---

## 📝 Instructions for Using This Template

This template is for **structured 1:1 meeting notes** processed from transcripts or written during the meeting.

### Key Sections:

**Discussion Topics**
- Group related discussions under clear headings
- Include status, context, and next steps
- Use bullet points for clarity

**Action Items**
- Use checkboxes [ ] for tracking
- Include owner name (must match `PEOPLE_ALIASES` in meeting_processor.py)
- Include due dates
- These will auto-populate to person profiles if you use `--update-people`

**Notes**
- General observations
- Context that doesn't fit elsewhere
- Items important for future reference

**Follow-up**
- What to discuss next meeting
- Open questions
- Pending items

### Frontmatter Fields:

```yaml
date: YYYY-MM-DD           # Meeting date (required)
type: 1on1                 # Meeting type (required)
title: Meeting title       # Brief descriptive title (required)
attendees: [Person A, B]   # List of attendees (required)
```

### File Naming:

Save as: `knowledge/meetings/notes/YYYY-MM-DD_{meeting-slug}.md`

**Example:** `knowledge/meetings/notes/2026-04-27_alice-1on1.md`

### After Creating This Note:

Index it:
```bash
python .github/skills/meeting-intelligence/scripts/meeting_processor.py store knowledge/meetings/notes/2026-04-27_alice-1on1.md --update-people
```

The `--update-people` flag will:
- Extract action items
- Match "Team Member" to their profile in `knowledge/people/`
- Append action items to their "## Active Action Items" section
