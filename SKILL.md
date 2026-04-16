---
name: saas-training-generator
description: >
  Analyze any SaaS codebase to auto-generate professional step-by-step training PDFs organized by user role and activity.
  Creates SOPs (Standard Operating Procedures) for every feature the system offers, one training guide per user profile.
  Use this skill whenever the user asks to create training materials, user guides, SOPs, onboarding documentation,
  help docs, or any end-user documentation from a codebase. Also trigger when someone says "generate training",
  "create SOPs", "user manual", "document how to use the system", "training PDFs", "onboarding guide",
  "teach users how to use this", or any request to produce user-facing documentation from code.
  Works with any web framework and any database.
---

# SaaS Training Generator

Read a SaaS codebase, understand who uses it and what they can do, then produce a complete set of training PDFs — one per user role — with step-by-step SOPs for every activity.

## The Process

```
Discover (read code) → Map (roles × features) → Validate (with user) → Write (markdown) → Export (PDF)
```

---

## Phase 1 — Discovery

Systematically read the codebase to answer three questions:
1. **Who** are the different types of users? (roles/profiles)
2. **What** can each user do? (features/actions)
3. **How** do they do it? (navigation paths, forms, workflows)

### What to read (in priority order)

| What | Why | Where to look |
|------|-----|----------------|
| Database schema | Domain entities, relationships, business rules, role definitions | `migrations/`, `schema.prisma`, `models.py`, `db/migrate/` |
| Auth & permissions | User roles, what each role can access | middleware, RLS policies, role enums, route guards, decorators |
| Routes & pages | Every screen in the system | `app/` directory (Next.js), `pages/`, router config |
| Navigation/sidebar | How users perceive the system structure | layout files, sidebar components, nav menus |
| Server actions / API | Operations users can perform (CRUD, state transitions) | `actions/`, `api/`, controllers |
| Form components | Field names, validation, required fields, select options | Page components with forms, dialogs, modals |
| State machines | Workflows with multiple steps (e.g., kanban, approval flows) | Status enums, CHECK constraints, workflow-related components |

Read `references/discovery_guide.md` for framework-specific patterns (Next.js, React, Vue, Laravel, Django, Rails, etc.).

### Discovery tips

- **Read the sidebar component first** — it's the user's mental model of the system. Every sidebar item = a module in the training guide.
- **CHECK constraints and enums reveal workflows** — `status IN ('draft','active','completed')` means there's a state machine worth documenting.
- **RLS policies tell you who can do what** — `USING (org_id = get_user_org(auth.uid()))` means multi-tenant, each org sees only their data.
- **Form validation rules become "important notes"** in the training — required fields, format constraints, min/max values.
- **Don't just read the happy path** — error handling, try/catch blocks, and toast messages reveal what can go wrong (→ troubleshooting section).

---

## Phase 2 — Mapping & Validation

Organize discoveries into a structured map and present it to the user before writing anything.

### The role-module-activity map

Build this structure:

```
[System Name]
│
├── Perfil: [Role 1 — e.g., Administrador]
│   ├── Módulo: [Module — e.g., Gestão de Usuários]
│   │   ├── Criar novo usuário
│   │   ├── Editar permissões
│   │   └── Desativar usuário
│   ├── Módulo: [Module — e.g., Dashboard]
│   │   └── Interpretar métricas e gráficos
│   └── ...
│
├── Perfil: [Role 2 — e.g., Gerente de Obra]
│   ├── Módulo: [Module]
│   │   └── ...
│   └── ...
│
└── Perfil: [Role 3 — e.g., Cliente]
    └── ...
```

### Present and validate

Show this map to the user and ask:
- "These are the roles and features I identified. Does this look right?"
- "Want me to rename anything to match how your users actually call these things?"
- "Any features I should skip or prioritize?"
- "What language should the training be in?" (default: match the UI language)

This step prevents wasted work. Don't skip it.

---

## Phase 3 — Generate Training Content

For each role, write a single Markdown file containing all SOPs for that role, organized by module.

### File naming

```
training-output/
├── [Project]-Guia-[Role1].md
├── [Project]-Guia-[Role2].md
└── ...
```

### Markdown template

Follow this structure exactly — the PDF generator parses it:

```markdown
---
title: "Guia de Treinamento — [Role Name]"
role: "[Role Name]"
project: "[Project Name]"
language: "pt-BR"
---

# [Project Name] — Guia de Treinamento
## Perfil: [Role Name]

> [1-2 sentence description: who this role is, what they're responsible for]

---

## Módulo: [Module Name]

### [Activity Title — start with a verb: "Criar", "Editar", "Visualizar", etc.]

**Objetivo:** [One sentence — what this accomplishes]

**Pré-requisitos:**
- [What the user needs before starting]
- [Required permissions, prior steps, data in hand]

**Passo a passo:**

1. **[Action verb] [what to do]**
   [What the user sees on screen, where exactly to click]
   > Dica: [Helpful non-obvious tip]

2. **[Next action]**
   [Detail about fields, options, expected behavior]

3. **[Next action]**
   [Detail]

**Resultado esperado:**
[What the user should see when the procedure is done correctly]

**Problemas comuns:**
| Problema | Solução |
|----------|---------|
| [Error message or confusion point] | [How to fix it] |
| [Another common issue] | [Resolution] |

---
```

### Writing guidelines

These make the difference between training docs people actually use vs. docs they ignore:

**Ground every instruction in real code.** Before writing "click the Save button", confirm the button exists, what it's labeled, and where it is. Read the component. Field names, button labels, menu items — all must match the actual UI exactly.

**Write for someone who has never seen this screen.** Don't say "fill in the form" — say "Fill in the 4 required fields: Nome (text), CPF (11 digits), Função (select from dropdown), and Status (defaults to Ativo)."

**Every step starts with an action verb.** Acesse, Clique, Preencha, Selecione, Confirme, Aguarde, Verifique. This makes steps scannable.

**Describe what changes on screen.** After "Click Save", add: "A green success toast appears and you're redirected to the listing page." Users need confirmation they did it right.

**Navigation paths use arrows.** Write `Menu lateral → Empreendimentos → Novo` so users can follow the path.

**Tips go in blockquotes with "Dica:".** Reserve them for genuinely non-obvious information — business rules, shortcuts, "if you don't see X, it means Y". Don't tip on obvious things.

**Troubleshooting comes from error handling in the code.** Read the catch blocks, validation messages, and toast errors. Each one is a potential troubleshooting entry.

**Mark unfinished features.** If a route exists but the page is a placeholder or under construction, note it: "Este módulo está em desenvolvimento e será disponibilizado em breve." Don't write fake SOPs for features that don't work yet.

---

## Phase 4 — Export to PDF

After all Markdown files are written, convert them to professional PDFs:

```bash
pip install fpdf2 2>/dev/null
python SKILL_PATH/scripts/generate_pdf.py training-output/
```

Replace `SKILL_PATH` with the actual path to this skill directory (where this SKILL.md lives).

The script reads every `.md` file in the directory and generates a `.pdf` alongside it. Each PDF gets:
- Professional dark cover page with project name and role
- Color-coded sections (modules in blue, SOPs with gray bars)
- Numbered steps with visual hierarchy
- Tip callout boxes
- Troubleshooting tables
- Page numbers and headers

### After generating

Tell the user:
- Where the PDFs are saved
- How many guides were generated and for which roles
- Total SOP count across all guides
- Suggest they review the PDFs and point out anything to adjust

---

## Quality Checklist

Before delivering, verify:

- [ ] Every SOP references actual UI elements confirmed by reading components
- [ ] Field names match what's in the code (labels, placeholders)
- [ ] Navigation paths are accurate (sidebar items, route structure)
- [ ] No SOPs for features that don't exist or aren't functional
- [ ] Troubleshooting entries come from real error handling in the code
- [ ] Each role guide covers ALL modules that role has access to
- [ ] The language matches the system's UI language
- [ ] PDFs generate without errors
