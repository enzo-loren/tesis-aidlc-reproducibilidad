#!/usr/bin/env python3
"""Build a visual PDF from the canonical Markdown guide (GUIA-V3.md).
Requires pandoc and xelatex (plus dot if mermaid fences are used).
Usage: python3 generar_guia_pdf.py GUIA-V3.md output-directory
Only writes to the chosen output directory.
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

source = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2]).resolve()
out.mkdir(parents=True, exist_ok=True)
for old in out.glob("figura-*.*"):
    old.unlink()
img_out = out / "imagenes"
if img_out.exists():
    shutil.rmtree(img_out)
img_src = source.parent / "imagenes"
if img_src.exists():
    shutil.copytree(img_src, img_out, ignore=shutil.ignore_patterns("src"))


def run(*args, **kwargs):
    return subprocess.run(args, cwd=out, check=True, **kwargs)


def quote(s):
    return json.dumps(s.replace("<br/>", "\n"), ensure_ascii=False)


def node_attrs(shape, label):
    if shape == "diamond":
        return (
            f'shape=box, style="rounded,filled", '
            f'fillcolor="#FEF7E6", color="#A66308", fontcolor="#4A2B00", '
            f'penwidth=1.3, label={quote(label)}'
        )
    if any(k in label for k in ("Hook", "Motor determinista")):
        return (
            f'shape=box, style="rounded,filled", '
            f'fillcolor="#E9F5F2", color="#1E6B63", fontcolor="#0F3D38", '
            f'penwidth=1.3, label={quote(label)}'
        )
    return (
        f'shape=box, style="rounded,filled", '
        f'fillcolor="#F1F5F9", color="#334E68", fontcolor="#102A43", '
        f'penwidth=1.15, label={quote(label)}'
    )


def diagram(m):
    global number
    number += 1
    lines = m.group(1).strip().splitlines()
    _orientation = lines.pop(0).split()[-1]
    nodes, edges = {}, []
    is_subgraph = any(l.strip().startswith("subgraph ") for l in lines)
    if is_subgraph:
        groups = {}
        group = None
        for line in lines:
            line = line.strip()
            g = re.fullmatch(r'subgraph (\w+)\["([^"]+)"\]', line)
            if g:
                group = g[1]
                groups[group] = [g[2]]
            elif line == "end":
                group = None
            elif group:
                n = re.fullmatch(r'\w+(?:\[\("([^"]+)"\)\]|\["([^"]+)"\])', line)
                assert n, line
                groups[group].append("· " + (n[1] or n[2]))
            else:
                e = re.fullmatch(r'(\w+)\s+<-->\s+(\w+)', line)
                assert e, line
                edges.append(f'{e[1]} -> {e[2]} [dir=both];')
        for k, labels in groups.items():
            nodes[k] = ("box", labels[0] + "\n" + "\n".join(labels[1:]))
    else:
        def node(raw):
            n = re.fullmatch(r'(\w+)(?:\["([^"]+)"\]|\{"([^"]+)"\})?', raw.strip())
            assert n, raw
            if n[2] or n[3]:
                v = ("diamond" if n[3] else "box", n[2] or n[3])
                assert n[1] not in nodes or nodes[n[1]] == v, raw
                nodes[n[1]] = v
            return n[1]

        for line in lines:
            e = re.fullmatch(r'\s*(.*?)\s*-->\s*(?:\|"([^"]+)"\|\s*)?(.*?)\s*', line)
            assert e, line
            a, b = node(e[1]), node(e[3])
            edges.append(f'{a} -> {b}' + (f' [label={quote(" " + e[2] + " ")}]' if e[2] else '') + ';')

    assert all(re.split(r"\s+", e)[0] in nodes for e in edges)
    rankdir = "LR" if _orientation in ("LR", "RL") else "TB"
    is_strip = rankdir == "LR" and not is_subgraph
    if {"C", "D", "E", "F", "G", "H", "I"} <= nodes.keys():
        ranks = [["C", "D"], ["E", "F"], ["G", "H", "I"]]
    elif {"N", "L", "N1", "L1", "N2", "L2"} <= nodes.keys():
        ranks = [["N", "L"], ["N1", "L1"], ["N2", "L2"]]
    else:
        ranks = []

    if {"H", "M", "P"} <= nodes.keys():
        nodesep, ranksep = "0.22", "0.24"
    else:
        nodesep = "0.18" if is_strip else "0.28"
        ranksep = "0.20" if is_strip else "0.28"

    header = (
        f'digraph G {{ graph [rankdir={rankdir}, bgcolor="white", '
        f'pad=0.08, nodesep={nodesep}, ranksep={ranksep}, splines=true];'
    )
    node_font = "12" if is_strip else "12.5"
    node_margin = "0.11,0.08" if is_strip else "0.14,0.09"
    node_style = f'node [fontname="Liberation Sans", fontsize={node_font}, margin="{node_margin}"];'
    edge_style = 'edge [fontname="Liberation Sans", fontsize=11, color="#486581", fontcolor="#334E68", arrowsize=0.68, penwidth=1.1];'
    body = [f'{k} [{node_attrs(shape, label)}];' for k, (shape, label) in nodes.items()]
    body.extend("{rank=same; " + "; ".join(rank) + ";}" for rank in ranks)
    name = f"figura-{number:02d}"
    (out / (name + ".dot")).write_text(
        "\n".join([header, node_style, edge_style, *body, *edges, "}"]),
        encoding="utf-8",
    )
    run("dot", "-Tpdf", name + ".dot", "-o", name + ".pdf")
    plain = run(
        "dot", "-Tplain", name + ".dot", stdout=subprocess.PIPE, text=True
    ).stdout.splitlines()[0].split()
    w, h = float(plain[2]), float(plain[3])
    if {"H", "M", "P"} <= nodes.keys():
        max_h = 4.50
    elif is_subgraph:
        max_h = 1.65
    elif is_strip:
        max_h = 1.55
    else:
        max_h = 3.30
    width = min(6.10, max_h * w / h)
    caption = m.group(2).strip()
    assert caption.startswith(f"Figura {number}. "), caption
    return f"\n![{caption.split('. ', 1)[1]}]({name}.pdf){{width={width:.2f}in}}\n"


s = source.read_text(encoding="utf-8")
expected_diagrams = len(re.findall(r'(?m)^```mermaid\s*$', s))
number = 0
if expected_diagrams > 0:
    s = re.sub(
        r'(?ms)^\x60\x60\x60mermaid\n(.*?)^\x60\x60\x60[ \t]*\n\s*\*(Figura \d+\. [^\n]+)\*[ \t]*$',
        diagram,
        s,
    )
    assert number == expected_diagrams, f"Parsed {number} of {expected_diagrams} mermaid diagrams"
    assert chr(96) * 3 + "mermaid" not in s

# Verify every referenced local image exists in out/imagenes
for img_ref in re.findall(r'!\[[^\]]*\]\((imagenes/[^)]+)\)', s):
    assert (out / img_ref).exists(), f"Missing image asset: {img_ref}"

title, _, rest = s.partition("\n")
assert title.startswith("# ")

# Split intro block (before first Level/Part or level-2 section) so Page 1 holds title, scope, TOC and decision table.
first_div = re.search(r'(?m)^#{1,2} ', rest)
assert first_div, "Expected at least one Level or level-2 heading"
intro_raw = rest[: first_div.start()].strip()
intro_lines = [l for l in intro_raw.splitlines() if not l.startswith("**Morris & Opazo")]
intro_md = "\n".join(intro_lines).strip()
decision_split = re.search(r'(?m)^### ', intro_md)
if decision_split:
    intro_top_md = intro_md[: decision_split.start()].strip()
    intro_bottom_md = intro_md[decision_split.start() :].strip()
else:
    intro_top_md = intro_md
    intro_bottom_md = ""
body_md = rest[first_div.start() :]

# Render Level/Part headers with clean banners and page break before Nivel 2.
def replace_part(match):
    label = match.group(1).strip()
    prefix = "\\clearpage\n\n" if not label.startswith(("Nivel 1.", "Parte I.")) else ""
    return f"{prefix}\\guiaparte{{{label}}}\n"

body_md = re.sub(r'(?m)^# ((?:Nivel [12]|Parte [IVX]+)\. [^\n]+)$', replace_part, body_md)

# Start Section 1 (procedures), Section 7 (worked example), Section 8 (quick sheet), and Technical Annex on their own pages.
body_md = re.sub(r'(?m)^## 1\. ', r'\\clearpage\n\n## 1. ', body_md, count=1)
body_md = re.sub(r'(?m)^## 7\. ', r'\\clearpage\n\n## 7. ', body_md, count=1)
body_md = re.sub(
    r'(?m)^## 8\. ',
    r'\\clearpage\n\\begingroup\\renewcommand{\\guiaTableSize}{\\small}\\small\\renewcommand{\\arraystretch}{0.98}\\titlespacing*{\\subsection}{0pt}{5pt}{2pt}\n\n## 8. ',
    body_md,
    count=1,
)
body_md = re.sub(
    r'(?m)^## Anexo técnico',
    r'\\endgroup\n\\clearpage\n\\phantomsection\\addcontentsline{toc}{part}{\\color{moNavy}Anexo técnico: órdenes de magnitud y calibración}\n\n## Anexo técnico',
    body_md,
    count=1,
)
body_md = re.sub(
    r'(?m)^### Referencias bibliográficas\s*$',
    r'\\begingroup\\footnotesize\\setlength{\\parskip}{1.5pt}\n\n### Referencias bibliográficas',
    body_md,
    count=1,
)
if "### Referencias bibliográficas" in body_md:
    body_md = body_md.rstrip() + "\n\n\\endgroup\n"

# Prevent breaking the subagent model flag across lines in Section 8 command table.
body_md = body_md.replace(
    "`/model set-current-as-default` (Kiro CLI)",
    r"\texttt{/model\newline\mbox{set-current-as-default}} (Kiro CLI)",
)


def protect_cli_flags(match):
    code = match.group(1)
    if "--" not in code:
        return match.group(0)
    def esc(token):
        return (
            token.replace("\\", r"\textbackslash{}")
            .replace("_", r"\_")
            .replace("$", r"\$")
            .replace("#", r"\#")
            .replace("--", "-{}-")
        )
    if len(code) <= 24:
        return r"\mbox{\texttt{" + esc(code) + r"}}"
    parts = code.split(" ")
    rendered = []
    for p in parts:
        ep = esc(p)
        if "--" in p:
            rendered.append(r"\mbox{" + ep + r"}")
        else:
            rendered.append(ep)
    return r"\texttt{" + " ".join(rendered) + r"}"


body_md = re.sub(
    r"(?m)^> \*\*En AI-DLC:\*\* ([^\n]+)$",
    lambda m: "```{=latex}\n\\begin{aidlcbox}\n```\n\n**En AI-DLC:** " + m.group(1) + "\n\n```{=latex}\n\\end{aidlcbox}\n```",
    body_md,
)

_fenced = re.split(r"(?ms)(^```[^\n]*\n.*?^```[ \t]*$)", body_md)
body_md = "".join(
    part if part.startswith("```") else re.sub(r"`([^`\n]+)`", protect_cli_flags, part)
    for part in _fenced
)

intro_bottom_wrapped = (
    "\n\\vspace{6pt}\\phantomsection\\addcontentsline{toc}{section}{Decisión rápida: cuándo adoptar este enfoque y cuándo evitarlo}\n"
    "\\begingroup\\renewcommand{\\guiaTableSize}{\\small}\\small\\renewcommand{\\arraystretch}{1.06}\n"
    + intro_bottom_md
    + "\n\\endgroup\n"
    if intro_bottom_md
    else ""
)

render_md = (
    intro_top_md
    + "\n\n\\guiaTOC\n"
    + intro_bottom_wrapped
    + "\n\\clearpage\n\n"
    + body_md
)
(out / "guia-render.md").write_text(render_md, encoding="utf-8")

(out / "cabecera.tex").write_text(
    r"""
\usepackage{xcolor}
\definecolor{moNavy}{HTML}{1B365D}
\definecolor{moSlate}{HTML}{334E68}
\definecolor{moTeal}{HTML}{1E6B63}
\definecolor{moShade}{HTML}{F4F7FA}
\definecolor{moTealBg}{HTML}{EDF7F5}
\definecolor{moBorder}{HTML}{BCCCDC}

\makeatletter
\renewcommand{\@maketitle}{%
  \begin{flushleft}
    {\LARGE\bfseries\color{moNavy}\@title\par}
    \vspace{3pt}
    {\normalsize\color{moSlate}\@author\par}
    \vspace{5pt}
    {\color{moNavy}\hrule height 1.2pt}
  \end{flushleft}
  \vspace{4pt}
}
\newcommand{\guiaTOC}{%
  \begingroup
    \vspace{-6pt}
    \setlength{\parskip}{0pt}
    \renewcommand{\baselinestretch}{0.74}\selectfont
    \footnotesize
    \tableofcontents
    \vspace{-6pt}
  \endgroup
}
\makeatother

\newcommand{\guiaparte}[1]{%
  \par\noindent\colorbox{moNavy}{\parbox{\dimexpr\linewidth-2\fboxsep\relax}{%
    \vspace{3pt}\hspace{4pt}{\large\bfseries\color{white}#1}\vspace{3pt}}}%
  \phantomsection\addcontentsline{toc}{part}{\color{moNavy}#1}%
  \par\vspace{8pt}
}

\usepackage{titlesec}
\titleformat{\section}{\Large\bfseries\color{moNavy}}{\thesection}{0.6em}{}[\vspace{2pt}{\color{moBorder}\titlerule[0.6pt]}]
\titleformat{\subsection}{\large\bfseries\color{moSlate}}{\thesubsection}{0.5em}{}
\titleformat{\subsubsection}{\normalsize\bfseries\color{moSlate}}{\thesubsubsection}{0.5em}{}
\titlespacing*{\section}{0pt}{11pt}{5pt}
\titlespacing*{\subsection}{0pt}{8pt}{3pt}
\titlespacing*{\subsubsection}{0pt}{6pt}{2pt}
\setcounter{tocdepth}{1}

\usepackage{fancyhdr}
\usepackage{float}
\usepackage{caption}
\captionsetup{font={small,it},labelfont={bf,normalfont,color=moNavy},skip=5pt}
\floatplacement{figure}{H}

\usepackage{tikz}
\newsavebox{\moquotebox}
\renewenvironment{quote}{%
  \par\vspace{3pt}\begin{lrbox}{\moquotebox}\begin{minipage}{\dimexpr\linewidth-19pt\relax}\small\color{moSlate}%
}{%
  \end{minipage}\end{lrbox}%
  \noindent\begin{tikzpicture}
    \node[fill=moShade,inner xsep=9pt,inner ysep=6pt,anchor=north west] (b) {\usebox{\moquotebox}};
    \fill[moNavy] (b.north west) rectangle ([xshift=2.8pt]b.south west);
  \end{tikzpicture}\par\vspace{3pt}%
}
\newsavebox{\moaidlcbox}
\newenvironment{aidlcbox}{%
  \par\vspace{1.5pt}\begin{lrbox}{\moaidlcbox}\begin{minipage}{\dimexpr\linewidth-19pt\relax}\small\color{moSlate}%
}{%
  \end{minipage}\end{lrbox}%
  \noindent\begin{tikzpicture}
    \node[fill=moTealBg,draw=moTeal!30,line width=0.4pt,inner xsep=8pt,inner ysep=4.5pt,anchor=north west] (b) {\usebox{\moaidlcbox}};
    \fill[moTeal] (b.north west) rectangle ([xshift=2.8pt]b.south west);
  \end{tikzpicture}\par\vspace{3pt}%
}

\usepackage{booktabs}
\usepackage{array}
\usepackage{longtable}
\usepackage{etoolbox}
\makeatletter\patchcmd{\l@part}{2.25em}{0.9em}{}{}\patchcmd{\l@section}{1.0em}{0.25em}{}{}\makeatother
\newcommand{\guiaTableSize}{\small}
\AtBeginEnvironment{longtable}{\guiaTableSize\renewcommand{\arraystretch}{1.10}}

\usepackage{microtype}
\pagestyle{fancy}
\fancyhf{}
\lhead{\small\color{moSlate} Morris \& Opazo}
\rhead{\small\color{moSlate} Guía inicial de adopción: procesos con LLM y AI-DLC}
\cfoot{\small\color{moSlate}\thepage}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\headrule}{\hbox to\headwidth{\color{moBorder}\leaders\hrule height \headrulewidth\hfill}}
\setlength{\headheight}{15pt}
\setlength{\parskip}{4pt}
\setlength{\parindent}{0pt}
\setlength{\emergencystretch}{2.5em}

\let\oldtexttt\texttt
\renewcommand{\texttt}[1]{\leavevmode{\color{moNavy}\oldtexttt{#1}}}
\AtBeginDocument{%
  \definecolor{shadecolor}{HTML}{F4F7FA}%
  \ifdef{\Shaded}{\AtBeginEnvironment{Shaded}{\small\vspace{-2pt}}}{}%
  \ifdef{\Highlighting}{\AtBeginEnvironment{Highlighting}{\small}}{}%
}
""",
    encoding="utf-8",
)

run(
    "pandoc",
    "guia-render.md",
    "--from=markdown+gfm_auto_identifiers+link_attributes",
    "--shift-heading-level-by=-1",
    "--pdf-engine=xelatex",
    "-M", "title=" + title[2:],
    "-M", "author=Morris & Opazo · Edición de diciembre de 2026 · Válida para AI-DLC v2.11.2 sobre Kiro CLI 2.35.1",
    "-M", "date=",
    "-M", "lang=es-CL",
    "-V", "geometry:margin=19mm",
    "-V", "papersize:letter",
    "-V", "fontsize=10pt",
    "-V", "mainfont=Liberation Sans",
    "-V", "monofont=Source Code Pro",
    "-V", "monofontoptions=Scale=0.88",
    "-V", "colorlinks=true",
    "-V", "linkcolor=moNavy",
    "-V", "urlcolor=moTeal",
    "-V", "toccolor=moNavy",
    "-H", "cabecera.tex",
    "-o", "GUIA-V3.pdf",
)
print(out / "GUIA-V3.pdf")
