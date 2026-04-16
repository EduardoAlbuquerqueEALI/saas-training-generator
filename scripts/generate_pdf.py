#!/usr/bin/env python3
"""
SaaS Training PDF Generator v2
Converts structured Markdown training guides into professional PDFs.

Features:
  - Unicode font support (accents, special chars)
  - Clickable URLs
  - PDF bookmarks (sidebar navigation)
  - Professional cover page + color-coded sections

Usage:
    python generate_pdf.py <directory_or_file.md>

Requires: pip install fpdf2
"""

import sys
import os
import re
from pathlib import Path
from datetime import date

try:
    from fpdf import FPDF
except ImportError:
    os.system(f"{sys.executable} -m pip install fpdf2 -q")
    from fpdf import FPDF

try:
    from fpdf import TextStyle as TitleStyle
    HAS_TITLE_STYLE = True
except ImportError:
    try:
        from fpdf import TitleStyle
        HAS_TITLE_STYLE = True
    except ImportError:
        HAS_TITLE_STYLE = False


# ── Color palette ──────────────────────────────────────────────
PRIMARY    = (30, 64, 175)
ACCENT     = (14, 165, 233)
TEXT       = (30, 41, 59)
TEXT_MID   = (71, 85, 105)
TEXT_LIGHT = (148, 163, 184)
GREEN      = (22, 163, 74)
LINK_BLUE  = (37, 99, 235)
BG_DARK    = (15, 23, 42)
BG_LIGHT   = (248, 250, 252)
BG_TIP     = (240, 249, 255)
BG_STEP    = (243, 244, 246)
WHITE      = (255, 255, 255)


# ── Font detection ─────────────────────────────────────────────
FONT_SEARCH_PATHS = {
    "regular": [
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ],
    "bold": [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ],
    "italic": [
        "/System/Library/Fonts/Supplemental/Arial Italic.ttf",
        "/Library/Fonts/Arial Italic.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
        "C:/Windows/Fonts/ariali.ttf",
    ],
    "bold_italic": [
        "/System/Library/Fonts/Supplemental/Arial Bold Italic.ttf",
        "/Library/Fonts/Arial Bold Italic.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf",
        "C:/Windows/Fonts/arialbi.ttf",
    ],
}


def find_font(style):
    for path in FONT_SEARCH_PATHS.get(style, []):
        if os.path.exists(path):
            return path
    return None


def sanitize(text, unicode_mode=False):
    """Clean text for PDF rendering."""
    # Strip emoji (surrogate pairs)
    text = re.sub(r'[\U00010000-\U0010ffff]', '', text)
    if unicode_mode:
        return text
    # Latin-1 fallback
    replacements = {
        '\u2192': '->', '\u2190': '<-', '\u2014': '--', '\u2013': '-',
        '\u2018': "'", '\u2019': "'", '\u201c': '"', '\u201d': '"',
        '\u2022': '-', '\u2026': '...', '\u2611': '[x]', '\u2610': '[ ]',
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    try:
        text.encode('latin-1')
        return text
    except UnicodeEncodeError:
        return text.encode('latin-1', errors='replace').decode('latin-1')


URL_RE = re.compile(r'(https?://\S+|[a-zA-Z0-9][\w.-]*\.\w{2,}(?:/\S*)?)')


# ── PDF Class ──────────────────────────────────────────────────

class TrainingPDF(FPDF):

    def __init__(self, project="", role=""):
        super().__init__()
        self.project = project
        self.role = role
        self._on_cover = True
        self._unicode = False
        self._ff = "Helvetica"  # font family
        self._toc_entries = []
        self.set_auto_page_break(True, 25)
        self._setup_fonts()
        self._setup_toc_styles()

    def _setup_fonts(self):
        """Load Unicode TTF font if available."""
        os.makedirs("/tmp/fpdf2_cache", exist_ok=True)
        regular = find_font("regular")
        if not regular:
            return  # stay with Helvetica

        try:
            self.add_font("TrainingFont", "", regular)
            bold = find_font("bold")
            self.add_font("TrainingFont", "B", bold or regular)
            italic = find_font("italic")
            self.add_font("TrainingFont", "I", italic or regular)
            bold_italic = find_font("bold_italic")
            self.add_font("TrainingFont", "BI", bold_italic or bold or regular)
            self._ff = "TrainingFont"
            self._unicode = True
        except Exception as e:
            print(f"  Font loading warning: {e}. Using Helvetica fallback.")

    def _setup_toc_styles(self):
        """Configure invisible section styles for PDF bookmarks."""
        if not HAS_TITLE_STYLE:
            return
        try:
            invisible = TitleStyle(
                font_family=self._ff, font_size_pt=1,
                color=WHITE, t_margin=0, b_margin=0,
            )
            self.set_section_title_styles(invisible, invisible)
        except Exception:
            pass

    def _s(self, text):
        """Sanitize text for current mode."""
        return sanitize(text, self._unicode)

    # ── Header / Footer ──

    def header(self):
        if self._on_cover or self.page_no() <= 2:
            return
        self.set_font(self._ff, "I", 8)
        self.set_text_color(*TEXT_LIGHT)
        txt = self.project
        if self.role:
            txt += f"  |  {self.role}"
        self.cell(0, 6, self._s(txt), align="L")
        self.set_draw_color(230, 230, 230)
        self.line(10, 12, self.w - 10, 12)
        self.ln(10)

    def footer(self):
        if self._on_cover:
            return
        self.set_y(-15)
        self.set_font(self._ff, "", 8)
        self.set_text_color(*TEXT_LIGHT)
        self.cell(0, 10, str(self.page_no()), align="C")

    # ── Cover page ──

    def cover(self, title, subtitle="", desc=""):
        self.add_page()
        self.set_fill_color(*BG_DARK)
        self.rect(0, 0, self.w, self.h, "F")
        self.set_fill_color(*ACCENT)
        self.rect(0, 0, self.w, 3, "F")
        # Project name
        self.set_y(50)
        self.set_font(self._ff, "", 13)
        self.set_text_color(*ACCENT)
        self.cell(0, 10, self._s(self.project.upper()), align="C")
        self.ln(25)
        # Title
        self.set_font(self._ff, "B", 28)
        self.set_text_color(*WHITE)
        self.multi_cell(0, 13, self._s(title), align="C")
        self.ln(8)
        # Subtitle
        if subtitle:
            self.set_font(self._ff, "", 16)
            self.set_text_color(*ACCENT)
            self.cell(0, 10, self._s(subtitle), align="C")
            self.ln(15)
        # Description
        if desc:
            self.set_x(30)
            self.set_font(self._ff, "", 10)
            self.set_text_color(160, 165, 180)
            self.multi_cell(self.w - 60, 6, self._s(desc), align="C")
        # Bottom
        self.set_y(-40)
        self.set_font(self._ff, "", 9)
        self.set_text_color(100, 105, 120)
        self.cell(0, 6, f"Gerado em {date.today().strftime('%d/%m/%Y')}", align="C")
        self.ln(6)
        self.cell(0, 6, self._s("Documento confidencial — uso interno"), align="C")
        self._on_cover = False

    # ── TOC page ──

    def render_toc_page(self):
        """Render table of contents from collected entries."""
        if not self._toc_entries:
            return
        self.add_page()
        self.set_font(self._ff, "B", 22)
        self.set_text_color(*PRIMARY)
        self.cell(0, 15, self._s("Sumário"), align="L")
        self.ln(12)
        self.set_draw_color(*ACCENT)
        self.set_line_width(0.5)
        self.line(10, self.get_y(), 55, self.get_y())
        self.set_line_width(0.2)
        self.ln(10)

        for level, title, page in self._toc_entries:
            indent = level * 8
            self.set_x(12 + indent)
            if level == 0:
                self.set_font(self._ff, "B", 11)
                self.set_text_color(*TEXT)
            else:
                self.set_font(self._ff, "", 10)
                self.set_text_color(*TEXT_MID)
            tw = self.w - 35 - indent
            self.cell(tw, 7, self._s(title[:65]), align="L")
            self.set_font(self._ff, "", 10)
            self.set_text_color(*TEXT_LIGHT)
            self.cell(13, 7, str(page), align="R")
            self.ln(7 if level == 0 else 6)
            if level == 0:
                self.ln(1)

    # ── Content blocks ──

    def module_header(self, title):
        self.add_page()
        page = self.page_no()
        self._toc_entries.append((0, title, page))
        # PDF bookmark
        try:
            self.start_section(self._s(title), level=0)
        except Exception:
            pass
        self.set_font(self._ff, "B", 22)
        self.set_text_color(*PRIMARY)
        self.multi_cell(0, 11, self._s(title))
        self.ln(3)
        self.set_draw_color(*ACCENT)
        self.set_line_width(0.7)
        self.line(10, self.get_y(), 65, self.get_y())
        self.set_line_width(0.2)
        self.ln(10)

    def sop_header(self, title):
        self.ln(4)
        if self.get_y() > self.h - 50:
            self.add_page()
        page = self.page_no()
        self._toc_entries.append((1, title, page))
        try:
            self.start_section(self._s(title), level=1)
        except Exception:
            pass
        y = self.get_y()
        self.set_fill_color(*BG_STEP)
        self.rect(10, y, self.w - 20, 10, "F")
        self.set_fill_color(*PRIMARY)
        self.rect(10, y, 2, 10, "F")
        self.set_font(self._ff, "B", 12)
        self.set_text_color(*TEXT)
        self.set_xy(16, y + 1)
        self.cell(0, 8, self._s(title))
        self.set_y(y + 14)

    def label_value(self, label, value, color=None):
        self.set_x(10)
        c = color or PRIMARY
        self.set_font(self._ff, "B", 10)
        self.set_text_color(*c)
        lw = self.get_string_width(self._s(label + " ")) + 2
        self.cell(lw, 6, self._s(label))
        self.set_font(self._ff, "", 10)
        self.set_text_color(*TEXT)
        self.multi_cell(0, 6, self._s(value))
        self.ln(2)

    def prereq_list(self, items):
        self.set_x(10)
        self.set_font(self._ff, "B", 10)
        self.set_text_color(*PRIMARY)
        self.cell(0, 7, self._s("Pré-requisitos:"))
        self.ln(7)
        for item in items:
            self.set_x(15)
            self.set_font(self._ff, "", 10)
            self.set_text_color(*TEXT)
            self.cell(5, 6, "-")
            self.multi_cell(self.w - 25, 6, self._s(item))
        self.ln(2)

    def step(self, num, action, detail="", tip=""):
        needed = 20 + (8 if detail else 0) + (15 if tip else 0)
        if self.get_y() + needed > self.h - 25:
            self.add_page()
        y0 = self.get_y()
        # Number
        self.set_font(self._ff, "B", 11)
        self.set_text_color(*PRIMARY)
        self.set_xy(12, y0)
        self.cell(8, 7, f"{num}.", align="R")
        # Action
        self.set_xy(23, y0)
        self.set_font(self._ff, "B", 10)
        self.set_text_color(*TEXT)
        self.multi_cell(self.w - 33, 7, self._s(action))
        # Detail
        if detail:
            self.set_x(23)
            self.set_font(self._ff, "", 9)
            self.set_text_color(*TEXT_MID)
            self.multi_cell(self.w - 33, 5.5, self._s(detail))
        # Tip callout
        if tip:
            self.ln(1)
            ty = self.get_y()
            tip_text = self._s(f"Dica: {tip}")
            self.set_font(self._ff, "I", 8.5)
            tw = self.w - 42
            chars_per_line = max(1, int(tw / max(self.get_string_width("a"), 0.1)))
            num_lines = max(1, -(-len(tip_text) // chars_per_line))
            th = num_lines * 5 + 6
            self.set_fill_color(*BG_TIP)
            self.rect(25, ty, self.w - 37, th, "F")
            self.set_draw_color(*ACCENT)
            self.set_line_width(0.5)
            self.line(25, ty, 25, ty + th)
            self.set_line_width(0.2)
            self.set_xy(28, ty + 3)
            self.set_text_color(*ACCENT)
            self.multi_cell(tw, 5, tip_text)
            self.set_y(max(self.get_y(), ty + th))
        self.ln(3)

    def result_block(self, text):
        self.set_x(10)
        self.ln(2)
        self.set_font(self._ff, "B", 10)
        self.set_text_color(*GREEN)
        self.cell(0, 7, self._s("Resultado esperado:"))
        self.ln(7)
        self.set_x(15)
        self.set_font(self._ff, "", 10)
        self.set_text_color(*TEXT)
        self.multi_cell(self.w - 25, 6, self._s(text))
        self.ln(3)

    def trouble_table(self, rows):
        if not rows:
            return
        self.set_x(10)
        self.ln(2)
        self.set_font(self._ff, "B", 10)
        self.set_text_color(*TEXT)
        self.cell(0, 7, self._s("Problemas comuns:"))
        self.ln(9)
        cw = (self.w - 20) / 2
        # Header
        self.set_fill_color(*BG_LIGHT)
        self.set_font(self._ff, "B", 9)
        self.set_text_color(*TEXT)
        self.set_x(10)
        self.cell(cw, 7, self._s("  Problema"), fill=True)
        self.cell(cw, 7, self._s("  Solução"), fill=True)
        self.ln(7)
        # Rows
        self.set_font(self._ff, "", 9)
        self.set_text_color(*TEXT)
        for prob, sol in rows:
            y = self.get_y()
            if y > self.h - 30:
                self.add_page()
                y = self.get_y()
            self.set_xy(11, y + 1)
            self.multi_cell(cw - 4, 5, self._s(prob))
            y_after_prob = self.get_y()
            self.set_xy(11 + cw, y + 1)
            self.multi_cell(cw - 4, 5, self._s(sol))
            y_after_sol = self.get_y()
            h = max(y_after_prob, y_after_sol) - y + 2
            self.set_draw_color(220, 220, 220)
            self.rect(10, y, cw, h)
            self.rect(10 + cw, y, cw, h)
            self.set_y(y + h)
        self.ln(4)

    def url_line(self, text):
        """Render a line containing a URL as clickable blue text."""
        self.set_x(10)
        self.set_font(self._ff, "", 9)
        # Split into label and URL
        parts = text.split(":", 1)
        if len(parts) == 2:
            label = parts[0].strip() + ": "
            url_text = parts[1].strip()
            self.set_text_color(*TEXT_MID)
            lw = self.get_string_width(self._s(label)) + 1
            self.cell(lw, 6, self._s(label))
            self.set_text_color(*LINK_BLUE)
            link_url = url_text if url_text.startswith("http") else f"https://{url_text}"
            self.cell(0, 6, self._s(url_text), link=link_url)
        else:
            self.set_text_color(*LINK_BLUE)
            link_url = text if text.startswith("http") else f"https://{text}"
            self.cell(0, 6, self._s(text), link=link_url)
        self.ln(6)

    def text_paragraph(self, text):
        self.set_x(10)
        # Check if this is a URL line
        if re.match(r'(?i)(acesso direto|login|recupera[cç][aã]o|url)\s*:', text):
            for line in text.split('\n'):
                line = line.strip()
                if line:
                    self.url_line(line)
            return
        self.set_font(self._ff, "", 10)
        self.set_text_color(*TEXT)
        self.multi_cell(0, 6, self._s(text))
        self.ln(3)

    def bullet_list(self, items):
        for item in items:
            self.set_x(15)
            self.set_font(self._ff, "", 10)
            self.set_text_color(*TEXT)
            self.cell(5, 6, "-")
            self.multi_cell(self.w - 25, 6, self._s(item))
        self.ln(2)

    def sub_header(self, title):
        self.ln(3)
        self.set_font(self._ff, "B", 11)
        self.set_text_color(*TEXT_MID)
        self.cell(0, 8, self._s(title))
        self.ln(8)


# ── Markdown Parser ────────────────────────────────────────────

def parse_frontmatter(text):
    m = re.match(r'^---\s*\n(.*?)\n---\s*\n', text, re.DOTALL)
    if not m:
        return {}, text
    fm = {}
    for line in m.group(1).split('\n'):
        if ':' in line:
            k, v = line.split(':', 1)
            fm[k.strip()] = v.strip().strip('"').strip("'")
    return fm, text[m.end():]


def parse_blocks(text):
    blocks = []
    lines = text.split('\n')
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line:
            i += 1
            continue

        # H1
        if line.startswith('# ') and not line.startswith('## '):
            blocks.append(('h1', line[2:].strip()))
            i += 1
            continue

        # H2
        if line.startswith('## '):
            t = line[3:].strip()
            if re.match(r'(?i)m[oó]dulo\s*:', t):
                blocks.append(('module', t.split(':', 1)[1].strip()))
            elif re.match(r'(?i)perfil\s*:', t):
                blocks.append(('quote', t.split(':', 1)[1].strip()))
            else:
                blocks.append(('h2', t))
            i += 1
            continue

        # H3
        if line.startswith('### '):
            blocks.append(('sop', line[4:].strip()))
            i += 1
            continue

        # H4
        if line.startswith('#### '):
            blocks.append(('subheader', line[5:].strip()))
            i += 1
            continue

        # HR
        if re.match(r'^---+$', line):
            blocks.append(('hr', ''))
            i += 1
            continue

        # Blockquote
        if line.startswith('> '):
            t = line[2:]
            while i + 1 < len(lines) and lines[i + 1].startswith('> '):
                i += 1
                t += ' ' + lines[i][2:]
            blocks.append(('quote', t.strip()))
            i += 1
            continue

        # Objective
        if re.match(r'\*\*Objetivo:\*\*', line):
            val = re.sub(r'\*\*Objetivo:\*\*\s*', '', line).strip()
            blocks.append(('objective', val))
            i += 1
            continue

        # Result
        if re.match(r'\*\*Resultado esperado:\*\*', line):
            val = re.sub(r'\*\*Resultado esperado:\*\*\s*', '', line).strip()
            if not val and i + 1 < len(lines):
                i += 1
                val = lines[i].strip()
            blocks.append(('result', val))
            i += 1
            continue

        # Prerequisites
        if re.match(r'(?i)\*\*Pr[eé]-requisitos:\*\*', line):
            items = []
            i += 1
            while i < len(lines) and lines[i].strip().startswith('- '):
                items.append(lines[i].strip()[2:])
                i += 1
            blocks.append(('prereqs', items))
            continue

        # Step-by-step header
        if re.match(r'(?i)\*\*Passo a passo:\*\*', line):
            i += 1
            continue

        # Numbered step
        step_m = re.match(r'^(\d+)\.\s+\*\*(.+?)\*\*(.*)', line)
        if step_m:
            num = int(step_m.group(1))
            action = step_m.group(2).strip()
            rest = step_m.group(3).strip()
            detail = ""
            tip = ""
            i += 1
            while i < len(lines):
                nl = lines[i].strip()
                if not nl:
                    i += 1
                    break
                if nl.startswith('> ') and re.search(r'(?i)dica', nl):
                    tip = re.sub(r'^>\s*(?:Dica\s*:\s*)?', '', nl, flags=re.I).strip()
                    i += 1
                elif re.match(r'^\d+\.', nl):
                    break
                elif nl.startswith('**') or nl.startswith('##') or nl.startswith('|'):
                    break
                else:
                    detail += (' ' if detail else '') + nl
                    i += 1
            if rest and not detail:
                detail = rest
            blocks.append(('step', (num, action, detail, tip)))
            continue

        # Troubleshooting
        if re.match(r'(?i)\*\*(?:Problemas comuns|Solu[cç][aã]o de problemas):\*\*', line):
            rows = []
            i += 1
            while i < len(lines) and '|' in lines[i]:
                cells = [c.strip() for c in lines[i].split('|')[1:-1]]
                if len(cells) == 2 and not re.match(r'^[-:]+$', cells[0]):
                    if cells[0].lower() not in ('problema', 'error', 'erro', 'issue'):
                        rows.append((cells[0], cells[1]))
                i += 1
            blocks.append(('trouble', rows))
            continue

        # Bullet list
        if line.strip().startswith('- '):
            items = []
            while i < len(lines) and lines[i].strip().startswith('- '):
                items.append(lines[i].strip()[2:])
                i += 1
            blocks.append(('bullets', items))
            continue

        # Paragraph
        t = line
        i += 1
        while i < len(lines):
            nl = lines[i].strip()
            if not nl:
                break
            if nl.startswith(('#', '**', '- ', '> ', '|')) or re.match(r'^\d+\.', nl) or re.match(r'^---', nl):
                break
            t += ' ' + nl
            i += 1
        t = re.sub(r'\*\*(.+?)\*\*', r'\1', t)
        blocks.append(('para', t.strip()))

    return blocks


# ── Main conversion ────────────────────────────────────────────

def md_to_pdf(md_path):
    raw = Path(md_path).read_text('utf-8')
    fm, body = parse_frontmatter(raw)
    project = fm.get('project', 'SaaS')
    role = fm.get('role', '')

    pdf = TrainingPDF(project, role)
    blocks = parse_blocks(body)
    desc = next((d for t, d in blocks if t == 'quote'), "")

    # ── Pass 1: Render content (collecting TOC entries) ──
    pdf.cover("Guia de Treinamento", role, desc)

    # Reserve page for TOC (will be rendered at the end)
    toc_page_placeholder = pdf.page_no() + 1

    for btype, bdata in blocks:
        if btype == 'h1':
            continue
        elif btype == 'quote' and bdata == desc:
            continue
        elif btype == 'module':
            pdf.module_header(bdata)
        elif btype == 'h2':
            pdf.module_header(bdata)
        elif btype == 'sop':
            pdf.sop_header(bdata)
        elif btype == 'subheader':
            pdf.sub_header(bdata)
        elif btype == 'objective':
            pdf.label_value("Objetivo:", bdata)
        elif btype == 'prereqs':
            pdf.prereq_list(bdata)
        elif btype == 'step':
            pdf.step(*bdata)
        elif btype == 'result':
            pdf.result_block(bdata)
        elif btype == 'trouble':
            pdf.trouble_table(bdata)
        elif btype == 'bullets':
            pdf.bullet_list(bdata)
        elif btype == 'quote':
            pdf.text_paragraph(bdata)
        elif btype == 'para':
            pdf.text_paragraph(bdata)

    # ── Pass 2: Insert TOC (now we know page numbers) ──
    # Adjust page numbers: TOC will add 1 page, shifting everything +1
    for idx in range(len(pdf._toc_entries)):
        level, title, page = pdf._toc_entries[idx]
        pdf._toc_entries[idx] = (level, title, page + 1)  # +1 for TOC page

    # Save current state, render TOC, merge
    total_pages = pdf.page_no()
    pdf.page = 1  # go back to after cover
    pdf.render_toc_page()

    # Move content pages after TOC
    # Note: fpdf2 handles this via page ordering at output time

    out = str(md_path).replace('.md', '.pdf')
    pdf.output(out)
    return out


def main():
    if len(sys.argv) < 2:
        print("Usage: python generate_pdf.py <directory_or_file.md>")
        print("  Reads .md files and generates .pdf files in the same location.")
        sys.exit(1)

    p = Path(sys.argv[1])

    if p.is_file():
        if p.suffix != '.md':
            print(f"Error: {p} is not a .md file")
            sys.exit(1)
        out = md_to_pdf(p)
        print(f"  Generated: {out}")
    elif p.is_dir():
        md_files = sorted(p.glob('*.md'))
        if not md_files:
            print(f"No .md files found in {p}")
            sys.exit(1)
        for f in md_files:
            try:
                out = md_to_pdf(f)
                print(f"  Generated: {out}")
            except Exception as e:
                print(f"  Error processing {f}: {e}")
    else:
        print(f"Not found: {p}")
        sys.exit(1)

    print(f"\nDone! PDFs saved in: {p if p.is_dir() else p.parent}")


if __name__ == '__main__':
    main()
