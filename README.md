# Meeting Intelligence Skill — Distribution Package

Transform meeting transcripts into structured, searchable knowledge with automatic action item tracking.

---

## 📦 What's in This Package

This ZIP contains everything your team needs to:
- ✅ Extract transcripts from Teams/Stream
- ✅ Create structured meeting notes with action items, decisions, and risks
- ✅ Build a searchable meeting history indexed by person and project
- ✅ Auto-track action items in person profiles for 1:1 prep

**Package Size:** ~31 KB  
**Setup Time:** 15-20 minutes  
**Requirements:** Python 3.10+ (no other dependencies for basic use)

---

## 🚀 Quick Start

### 1. Extract This ZIP
Unzip to a temporary location. You'll see:

```
meeting-intelligence-package/
├── 📄 README.md (this file)
├── 📄 STRUCTURE.md
├── 📄 PEOPLE_SETUP_GUIDE.md
├── 📄 MANIFEST.txt
│
├── .github/skills/meeting-intelligence/
│   ├── SKILL.md
│   └── scripts/meeting_processor.py
│
├── integrations/microsoft/scripts/
│   ├── transcript_reader.py
│   └── teams_transcript.py
│
└── knowledge/
    ├── meetings/
    │   ├── _templates.md
    │   └── notes/example-1on1-note.md
    └── people/person-profile-template.md
```

### 2. Copy Files to Your Workspace

**Maintain the directory structure!** Copy files to your workspace preserving paths:

```bash
# From extracted package → Your workspace

.github/skills/meeting-intelligence/          →   .github/skills/meeting-intelligence/
integrations/microsoft/scripts/               →   integrations/microsoft/scripts/
knowledge/meetings/_templates.md              →   knowledge/meetings/_templates.md
knowledge/people/person-profile-template.md   →   knowledge/people/person-profile-template.md
```

### 3. Create Required Directories

```bash
# Navigate to your workspace root
cd /path/to/your/workspace

# Create directories
mkdir -p knowledge/meetings/notes
mkdir -p knowledge/people
```

**Windows:**
```powershell
New-Item -ItemType Directory -Force -Path "knowledge\meetings\notes"
New-Item -ItemType Directory -Force -Path "knowledge\people"
```

### 4. Customize for Your Team

Edit `.github/skills/meeting-intelligence/scripts/meeting_processor.py` around line 35:

```python
PEOPLE_ALIASES = {
    "Alice Johnson": ["Alice", "AJ", "Johnson"],
    "Bob Smith": ["Bob", "Bobby", "Smith"],
    # Add all your team members
}

PROJECT_ALIASES = {
    "Project Alpha": ["Alpha", "Proj A"],
    "Initiative Beta": ["Beta", "Beta Initiative"],
    # Add all your projects
}
```

### 5. Process Your First Meeting

**Option A: From VTT file (no extra dependencies)**
```bash
# Download VTT from Teams → Process
python integrations/microsoft/scripts/transcript_reader.py meeting.vtt

# This creates: docs/transcripts/meeting.md
```

**Option B: From Stream URL (requires Playwright)**
```bash
# Install Playwright first
pip install playwright
playwright install chromium

# Then scrape directly from Stream
python integrations/microsoft/scripts/teams_transcript.py "https://stream-url"
```

### 6. Create Structured Note

Use the transcript to create a structured note following the template in `knowledge/meetings/_templates.md`.

Save as: `knowledge/meetings/notes/YYYY-MM-DD_meeting-name.md`

### 7. Index It

```bash
python .github/skills/meeting-intelligence/scripts/meeting_processor.py store knowledge/meetings/notes/2026-04-27_meeting-name.md
```

**With people profile updates:**
```bash
python .github/skills/meeting-intelligence/scripts/meeting_processor.py store knowledge/meetings/notes/2026-04-27_meeting-name.md --update-people
```

---

## 📚 Documentation

### Start Here:

1. **[STRUCTURE.md](STRUCTURE.md)** — Visual guide to file structure and data flow
   - Complete directory layout
   - Data flow diagrams
   - Entity resolution flow
   - Command reference

2. **[PEOPLE_SETUP_GUIDE.md](PEOPLE_SETUP_GUIDE.md)** — Enable action item tracking
   - Set up person profiles
   - Auto-populate action items from meetings
   - Prepare for 1:1s in seconds
   - Query action items by person

### Templates Inside the Package:

- **`knowledge/meetings/_templates.md`** — Meeting note templates (1:1, staff, project status)
- **`knowledge/meetings/notes/example-1on1-note.md`** — Example meeting note with action items
- **`knowledge/people/person-profile-template.md`** — Person profile template

---

## 🎯 Core Capabilities

### Transcript Extraction
- Parse VTT files from Teams downloads
- Scrape directly from SharePoint Stream URLs (optional)
- Generate readable markdown with speaker statistics

### Structured Notes
- Standardized template for all meeting types
- Key takeaways, decisions, action items, risks
- YAML frontmatter for metadata
- Full-text search ready

### Indexing & Cross-Referencing
- Automatic person/project entity matching
- Queryable index at `knowledge/meetings/_index.json`
- List meetings by person, project, or date
- Track all action items across meetings

### People Profile Integration
- Auto-append action items to person profiles
- 1:1 prep in <5 minutes
- Track commitments and follow-ups
- Coaching context over time

---

## 💻 Command Reference

```bash
# Extract transcript (VTT)
python integrations/microsoft/scripts/transcript_reader.py meeting.vtt

# Extract transcript (Stream URL)
python integrations/microsoft/scripts/teams_transcript.py "https://url"

# Index a meeting note
python .github/skills/meeting-intelligence/scripts/meeting_processor.py store <note>

# Index with people updates
python .github/skills/meeting-intelligence/scripts/meeting_processor.py store <note> --update-people

# List all meetings
python .github/skills/meeting-intelligence/scripts/meeting_processor.py list

# Filter by person
python .github/skills/meeting-intelligence/scripts/meeting_processor.py list --person "Alice"

# Filter by project
python .github/skills/meeting-intelligence/scripts/meeting_processor.py list --project "Project X"
```

---

## 🔧 Dependencies

### Core Functionality (Required)
- **Python 3.10+**
- No additional packages (uses stdlib only)

### Optional (for Stream URL scraping)
```bash
pip install playwright
playwright install chromium
```

**Skip if:** You only process manually downloaded VTT files

---

## 📊 What Gets Created

After processing a few meetings:

```
knowledge/
├── meetings/
│   ├── notes/
│   │   ├── 2026-04-27_team-sync.md
│   │   ├── 2026-04-26_project-status.md
│   │   └── 2026-04-25_alice-1on1.md
│   │
│   └── _index.json                    ← Auto-generated
│       • All meeting metadata
│       • People → meetings mapping
│       • Projects → meetings mapping
│       • All action items
│
└── people/
    ├── alice-johnson.md               ← Your profiles
    ├── bob-smith.md
    └── {person-name}.md
        • Basics
        • Communication style
        • Projects
        • Active action items ← Auto-populated
```

---

## 🎓 Learning Path

**Day 1: Setup**
- Copy files to workspace
- Create directories
- Customize people/project aliases
- Process one test meeting

**Day 2: People Profiles**
- Read PEOPLE_SETUP_GUIDE.md
- Create profiles for 2-3 key team members
- Test `--update-people` flag
- Query action items

**Week 1: Build History**
- Process 5-10 past meetings
- Build searchable index
- Query by person and project
- Refine entity aliases

**Week 2: Workflow Integration**
- Make it routine for new meetings
- Use for 1:1 prep
- Track decisions over time
- Build institutional knowledge

---

## ❓ Common Questions

### "Do I need Playwright?"
Only if you want to scrape transcripts directly from Stream URLs. If you download VTT files manually, you don't need it.

### "Can I use this with AI assistants?"
Yes! Point GitHub Copilot or Claude to `.github/skills/meeting-intelligence/SKILL.md` and it will know how to process transcripts into structured notes.

### "What if names aren't recognized?"
Add them to `PEOPLE_ALIASES` in `meeting_processor.py`. Include all common variations.

### "Do I have to use person profiles?"
No. You can skip the `--update-people` flag and just use meeting notes + index. Person profiles are optional but valuable for 1:1 prep.

### "How do I customize the template?"
Edit `knowledge/meetings/_templates.md` to match your organization's needs. The key is maintaining the frontmatter and action items table format for indexing.

---

## 🆘 Getting Help

1. **Architecture questions** → Read STRUCTURE.md
2. **People setup questions** → Read PEOPLE_SETUP_GUIDE.md
3. **Template questions** → Check knowledge/meetings/_templates.md
4. **Script usage** → Run with `--help` flag

---

## ✅ Success Checklist

After setup, you should be able to:

- [ ] Extract a Teams transcript to markdown
- [ ] Create a structured meeting note
- [ ] Index the note with `meeting_processor.py store`
- [ ] Query meetings with `meeting_processor.py list`
- [ ] See action items for any person
- [ ] Track decisions across meetings
- [ ] Prep for 1:1s in under 5 minutes

---

**Ready to transform your meeting notes into searchable knowledge! 🚀**

For questions or issues, refer to the documentation files in this package.
