# Meeting Intelligence — Complete File Structure & Data Flow

Visual guide for the meeting-intelligence skill file structure and processing pipeline.

---

## 📁 Complete Directory Structure

```
workspace-root/
│
├── 📁 .github/
│   └── 📁 skills/
│       └── 📁 meeting-intelligence/
│           │
│           ├── 📄 SKILL.md                                    ✅ CORE DOCUMENTATION
│           │   └── Complete skill documentation
│           │       • Agent workflows
│           │       • Template definitions
│           │       • Usage patterns
│           │       • Cross-reference logic
│           │
│           └── 📁 scripts/
│               └── 📄 meeting_processor.py                   ✅ INDEXING ENGINE
│                   └── Storage & indexing functions
│                       • store: Index structured notes
│                       • list: Query meetings/actions
│                       • Entity matching (people/projects)
│                       • Profile updates with action items
│
├── 📁 integrations/
│   └── 📁 microsoft/
│       │
│       ├── 📁 .browser_state/                               [AUTO-CREATED]
│       │   └── Playwright browser authentication
│       │       • Persistent login session
│       │       • Created on first Stream scrape
│       │       • DO NOT commit to git
│       │
│       └── 📁 scripts/
│           │
│           ├── 📄 transcript_reader.py                      ✅ VTT CONVERTER
│           │   └── VTT → Markdown converter
│           │       • Parse WebVTT format
│           │       • Generate readable markdown
│           │       • Speaker statistics
│           │       • No dependencies (stdlib only)
│           │
│           └── 📄 teams_transcript.py                       ✅ STREAM SCRAPER
│               └── Stream URL → Transcript extractor
│                   • Browser automation (Playwright)
│                   • Persistent auth session
│                   • Virtual scrolling handler
│                   • Requires: pip install playwright
│
└── 📁 knowledge/
    │
    ├── 📁 meetings/
    │   │
    │   ├── 📁 notes/                                        ✅ STRUCTURED NOTES
    │   │   │   └── Permanent meeting record
    │   │   │
    │   │   ├── 📄 2026-04-27_clv-project-status.md
    │   │   ├── 📄 2026-04-22_aravind-1on1.md
    │   │   └── 📄 YYYY-MM-DD_meeting-slug.md
    │   │       └── Naming: {date}_{slugified-title}
    │   │           • YAML frontmatter required
    │   │           • Follows structured template
    │   │           • Indexed by meeting_processor.py
    │   │
    │   ├── 📄 _index.json                                   ✅ CROSS-REFERENCE DB
    │   │   └── Auto-generated meeting index
    │   │       • All meeting metadata
    │   │       • People → meetings mapping
    │   │       • Projects → meetings mapping
    │   │       • Action items (owner, date, status)
    │   │       • Updated by: meeting_processor.py store
    │   │       • Queried by: meeting_processor.py list
    │   │
    │   └── 📄 _templates.md                                 ✅ NOTE TEMPLATES
    │       └── Meeting note templates
    │           • 1:1 template
    │           • Staff meeting template
    │           • Project status template
    │
    └── 📁 people/                                            ✅ PERSON PROFILES
        │   └── Individual profile files
        │
        ├── 📄 john-doe.md
        ├── 📄 jane-smith.md
        └── 📄 {person-slug}.md
            └── Profile structure:
                • Basics (title, role, contact)
                • Communication style
                • Projects & responsibilities
                • Coaching notes
                • Active action items (auto-updated)
```

---

## 🔄 Complete Data Flow Pipeline

### Phase 1: Transcript Acquisition

```
┌─────────────────────────────────────────────────────────────────┐
│                    DATA ACQUISITION LAYER                        │
└─────────────────────────────────────────────────────────────────┘

TWO ACQUISITION PATHS:

Path A: Manual VTT Download              Path B: Stream URL Scraping
┌────────────────────────┐               ┌────────────────────────┐
│  Teams Recap Page      │               │  SharePoint Stream URL │
│  → Download VTT        │               │  (from Teams/Email)    │
└──────────┬─────────────┘               └──────────┬─────────────┘
           │                                        │
           │ File download                          │ URL string
           │                                        │
           ▼                                        ▼
┌────────────────────────┐               ┌────────────────────────┐
│ transcript_reader.py   │               │ teams_transcript.py    │
│                        │               │ + Playwright browser   │
│ • Parse WebVTT         │               │                        │
│ • Extract speakers     │               │ • Open browser         │
│ • Extract timestamps   │               │ • Auth (first run)     │
│ • Format markdown      │               │ • Scroll & scrape      │
│ • Speaker stats        │               │ • Parse DOM text       │
└──────────┬─────────────┘               └──────────┬─────────────┘
           │                                        │
           └────────────────┬───────────────────────┘
                            │
                            ▼
                 ┌────────────────────────┐
                 │ docs/transcripts/      │
                 │ Meeting-Name.md        │
                 │                        │
                 │ READABLE TRANSCRIPT    │
                 │ (transient/optional)   │
                 └────────────────────────┘
```

### Phase 2: Content Processing

```
┌─────────────────────────────────────────────────────────────────┐
│                   CONTENT PROCESSING LAYER                       │
└─────────────────────────────────────────────────────────────────┘

                 ┌────────────────────────┐
                 │ Readable Transcript    │
                 │ (markdown)             │
                 └──────────┬─────────────┘
                            │
                            │ Manual read OR AI agent reads
                            │
                            ▼
                 ┌────────────────────────┐
                 │  HUMAN or AI AGENT     │
                 │  (GitHub Copilot etc)  │
                 │                        │
                 │  Reads: SKILL.md       │
                 │  Reads: transcript.md  │
                 │  Applies: template     │
                 └──────────┬─────────────┘
                            │
                            │ Produces structured output
                            │
                            ▼
                 ┌────────────────────────┐
                 │ STRUCTURED MEETING     │
                 │ NOTE (markdown)        │
                 │                        │
                 │ • YAML frontmatter     │
                 │ • Key Takeaways        │
                 │ • Decisions            │
                 │ • Action Items table   │
                 │ • Risks table          │
                 │ • Follow-ups           │
                 └──────────┬─────────────┘
                            │
                            │ Save to...
                            │
                            ▼
                 ┌────────────────────────┐
                 │ knowledge/meetings/    │
                 │ notes/                 │
                 │ YYYY-MM-DD_slug.md     │
                 │                        │
                 │ PERMANENT RECORD       │
                 └────────────────────────┘
```

### Phase 3: Indexing & Cross-Referencing

```
┌─────────────────────────────────────────────────────────────────┐
│                    INDEXING & STORAGE LAYER                      │
└─────────────────────────────────────────────────────────────────┘

                 ┌────────────────────────┐
                 │ Structured Note        │
                 │ (in notes/ folder)     │
                 └──────────┬─────────────┘
                            │
                            │ Command: meeting_processor.py store <path>
                            │
                            ▼
                 ┌────────────────────────────────────┐
                 │  meeting_processor.py              │
                 │                                    │
                 │  READS NOTE:                       │
                 │  • Parse YAML frontmatter          │
                 │  • Parse action items table        │
                 │  • Extract full text               │
                 │                                    │
                 │  ENTITY MATCHING:                  │
                 │  • Match people (aliases)          │
                 │  • Match projects (aliases)        │
                 │  • Extract action owners           │
                 │                                    │
                 │  BUILD CROSS-REFS:                 │
                 │  • Meeting → People mapping        │
                 │  • Meeting → Projects mapping      │
                 │  • Action items → Owners mapping   │
                 └──────────┬─────────────────────────┘
                            │
                            │ Updates multiple outputs...
                            │
              ┌─────────────┼─────────────┐
              │             │             │
              ▼             ▼             ▼
   ┌──────────────┐ ┌─────────────┐ ┌──────────────┐
   │ _index.json  │ │ People      │ │ Projects     │
   │              │ │ Profiles    │ │ Cross-ref    │
   │ • Meetings   │ │             │ │              │
   │ • People     │ │ person.md   │ │ Project →    │
   │ • Projects   │ │ + Actions   │ │ Meetings     │
   │ • Actions    │ │             │ │              │
   └──────────────┘ └─────────────┘ └──────────────┘
       QUERYABLE      ENRICHED         LINKABLE
```

### Phase 4: Querying & Insights

```
┌─────────────────────────────────────────────────────────────────┐
│                       QUERY & ACCESS LAYER                       │
└─────────────────────────────────────────────────────────────────┘

USER QUERIES:                          SYSTEM RESPONSE:

"List all meetings"                    meeting_processor.py list
    │                                          │
    └──────────────────────────────────────────┤
                                               │
"What are Alice's                      meeting_processor.py list
 action items?"                               --person "Alice"
    │                                          │
    └──────────────────────────────────────────┤
                                               │
"What happened in                      meeting_processor.py list
 Project X meetings?"                         --project "Project X"
    │                                          │
    └──────────────────────────────────────────┤
                                               │
                                               ▼
                                    ┌─────────────────────┐
                                    │  Reads _index.json  │
                                    │  Filters results    │
                                    │  Returns:           │
                                    │  • Meeting list     │
                                    │  • Action items     │
                                    │  • Cross-refs       │
                                    └─────────────────────┘
```

---

## 🎯 Entity Resolution Flow

How names and projects get matched across meetings:

```
STRUCTURED NOTE                    ENTITY CATALOGS              CROSS-REFERENCE INDEX
─────────────────                  ────────────────             ─────────────────────

Meeting metadata:                  PEOPLE_ALIASES = {
  attendees:                         "Alice Johnson": 
    - "Alice"                          ["Alice", "AJ"],
    - "Bob"                          "Bob Smith":
                                       ["Bob", "Bobby"]
Full text:                         }                           _index.json:
  "Alice mentioned                                             {
   the ProjectX                    PROJECT_ALIASES = {           "people": {
   deadline..."                      "Project X":                  "Alice Johnson": [
                                       ["ProjectX", "ProjX"]         "2026-04-27_...",
                         │           }                               "2026-04-22_..."
                         │                                         ],
                         ▼                                         "Bob Smith": [...]
                                                                  },
            ┌───────────────────────────┐                         "projects": {
            │  meeting_processor.py     │                           "Project X": [
            │  Entity Matcher           │                             "2026-04-27_..."
            │                           │                           ]
            │  1. Parse attendees       │──────────────────────►  },
            │  2. Scan full text        │                         "action_items": [
            │  3. Match aliases          │                           {
            │  4. Resolve canonical      │                             "action": "...",
            │  5. Build cross-refs       │                             "owner": "Alice",
            └───────────────────────────┘                             "meeting_id": "..."
                                                                    }
                                                                  ]
                                                                }
```

---

## 📊 Storage Model

```
knowledge/
│
├── meetings/
│   ├── notes/                    ← SOURCE OF TRUTH (structured notes)
│   │   └── *.md                  ← High-signal content only
│   │
│   ├── _index.json               ← DERIVED (rebuilt from notes)
│   │   └── Cross-reference DB
│   │
│   └── _templates.md             ← REFERENCE (templates for agents/humans)
│
└── people/
    └── *.md                      ← ENRICHED (profiles + auto-added actions)
        └── ## Active Action Items  ← Auto-updated by meeting_processor.py
```

**Key principle:** Notes are immutable source of truth. Index is derived and can be rebuilt.

---

## ⚡ Quick Command Reference

```bash
# EXTRACT TRANSCRIPT (choose one method)
python integrations/microsoft/scripts/transcript_reader.py meeting.vtt
python integrations/microsoft/scripts/teams_transcript.py "https://stream-url"

# PROCESS → CREATE STRUCTURED NOTE (manual or AI)
# Save to: knowledge/meetings/notes/YYYY-MM-DD_meeting-name.md

# INDEX THE NOTE
python .github/skills/meeting-intelligence/scripts/meeting_processor.py store knowledge/meetings/notes/2026-04-27_meeting.md

# QUERY MEETINGS
python .github/skills/meeting-intelligence/scripts/meeting_processor.py list
python .github/skills/meeting-intelligence/scripts/meeting_processor.py list --person "Alice"
python .github/skills/meeting-intelligence/scripts/meeting_processor.py list --project "Project X"
```

---

## 🔐 What Gets Committed to Git?

**Commit:**
- ✅ `.github/skills/meeting-intelligence/` (skill files)
- ✅ `integrations/microsoft/scripts/` (extraction scripts)
- ✅ `knowledge/meetings/notes/` (structured notes)
- ✅ `knowledge/meetings/_index.json` (cross-reference index)
- ✅ `knowledge/meetings/_templates.md` (templates)
- ✅ `knowledge/people/` (person profiles)

**Ignore:**
- ❌ `docs/transcripts/*.vtt` (transient VTT files)
- ❌ `docs/transcripts/*.md` (transient transcript markdown)
- ❌ `integrations/microsoft/.browser_state/` (auth cookies)

---

## 📈 Scalability

**Performance characteristics:**
- Indexing a note: ~100-500ms
- Querying index: <50ms
- 100 meetings indexed: ~500 KB total
- _index.json for 100 meetings: ~50-100 KB

**Limits:**
- No hard limits on number of meetings
- JSON index stays performant up to ~1000 meetings
- Beyond that, consider SQLite migration (future enhancement)

