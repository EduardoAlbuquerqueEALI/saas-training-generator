# SaaS Training Generator

A Claude Code skill that reads any SaaS codebase and auto-generates professional step-by-step training PDFs organized by user role.

**Input:** Your SaaS codebase
**Output:** One PDF training guide per user role, with SOPs for every feature

![Example PDF output](https://img.shields.io/badge/PDF-24%20pages-blue) ![Modules](https://img.shields.io/badge/modules-16-green) ![SOPs](https://img.shields.io/badge/SOPs-27-orange)

---

## What it does

1. **Discovers** your system by reading the database schema, auth/roles, routes, navigation, forms, and server actions
2. **Maps** everything into a structured Role x Module x Activity tree
3. **Validates** the map with you before writing anything
4. **Generates** markdown training guides following a standardized SOP template
5. **Exports** professional PDFs with cover page, color-coded sections, clickable URLs, and PDF bookmarks

## Example output

See the [examples/obra-manager](examples/obra-manager/) directory for real output generated from a Next.js + Supabase construction management SaaS:

- **Admin guide** -- 24 pages, 16 modules, 27 SOPs
- **Member guide** -- 7 pages, 5 modules, 5 SOPs

Each SOP includes:
- Objective
- Prerequisites
- Numbered step-by-step instructions (with real field names from the code)
- Expected result
- Troubleshooting table
- Direct URL to the page in the system

## Supported frameworks

| Framework | Tested |
|-----------|--------|
| Next.js (App Router) | Yes |
| Next.js (Pages Router) | Yes |
| React + Express | Yes |
| Vue / Nuxt | Supported |
| Laravel | Supported |
| Django | Supported |
| Ruby on Rails | Supported |

## Installation

### As a Claude Code skill

Copy the skill directory to your Claude Code skills folder:

```bash
cp -r saas-training-generator ~/.claude/skills/
```

Then just open Claude Code in any SaaS project and ask:

```
Generate training PDFs for this system
```

or in Portuguese:

```
Gera os treinamentos do sistema
```

### Standalone PDF generator

The PDF generator can also be used independently:

```bash
pip install fpdf2
python scripts/generate_pdf.py path/to/markdown-files/
```

## How the markdown template works

The skill generates markdown files following a specific template that the PDF generator knows how to parse:

```markdown
---
title: "Training Guide -- Admin"
role: "Admin"
project: "My SaaS"
language: "pt-BR"
---

# My SaaS -- Training Guide
## Profile: Admin

> Description of what this role does

---

## Module: User Management

Access: app.example.com/admin/users

### Create a new user

**Objective:** Add a team member to the system.

**Prerequisites:**
- Admin access
- New user's email

**Step by step:**

1. **Click "Users" in the sidebar**
   The user table will be displayed.

2. **Click "Invite User"**
   The invite form opens.

3. **Fill in email, name, and role**
   > Tip: The role can be changed later.

4. **Click "Send Invite"**

**Expected result:**
User appears in the table with pending status.

**Common issues:**
| Problem | Solution |
|---------|----------|
| Email already registered | Edit the existing user's permissions |
```

## Project structure

```
saas-training-generator/
├── SKILL.md                    # Main skill instructions for Claude
├── scripts/
│   └── generate_pdf.py         # Markdown to PDF converter (fpdf2)
├── references/
│   └── discovery_guide.md      # Framework-specific analysis patterns
└── examples/
    └── obra-manager/           # Real-world example output
        ├── ObraManager-Guia-Administrador.pdf
        ├── ObraManager-Guia-Administrador.md
        ├── ObraManager-Guia-Membro.pdf
        └── ObraManager-Guia-Membro.md
```

## PDF features

- Professional dark cover page with project name and role
- Unicode font support (accents, special characters)
- Color-coded module headers and SOP blocks
- Numbered steps with visual hierarchy
- Tip callout boxes (blue)
- Troubleshooting tables
- Clickable URLs for direct access to each module
- PDF bookmarks for sidebar navigation
- Page numbers and headers

## Requirements

- Python 3.8+
- fpdf2 (`pip install fpdf2`)
- Claude Code (for the full skill experience)

## License

MIT
