---

name: latex-module-report
description: Generate and maintain modular LaTeX technical reports for any BEAM-TTM subsystem. Use the Markdown documentation in the selected module and relevant project-wide documents as engineering sources. All generated LaTeX artifacts must remain inside the selected module's informe-latex/ directory.
-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

# BEAM-TTM Modular LaTeX Report

## Purpose

Generate, update, restructure and validate LaTeX technical reports for any
BEAM-TTM project module.

The repository is organized into subsystem/module directories such as:

```text
1-ADS-B/
2-obc/
3-comm-tm-tc/
5-eps/
6-adcs/
8-deploy/
arquitectura-general/
design-package/
```

A module may contain its own:

```text
informe-latex/
```

directory.

For example:

```text
2-obc/informe-latex/
```

The skill must work generically for any module and must not assume that the
active module is OBC.

---

# Core rule

For a requested module:

```text
<MODULE>/
```

all generated LaTeX source files and build artifacts must remain under:

```text
<MODULE>/informe-latex/
```

Example:

```text
2-obc/informe-latex/
```

Do not generate report files in the repository root.

Do not generate LaTeX files inside the Markdown documentation directories
outside `informe-latex/`.

Do not modify source Markdown files unless explicitly requested.

---

# Determine the active module

Before modifying the report, determine which module the user is working on.

The active module may be inferred from:

* the current working directory;
* files explicitly mentioned by the user;
* the requested subsystem;
* an existing `informe-latex/` directory.

Examples:

```text
2-obc/
3-comm-tm-tc/
5-eps/
```

Once identified, define conceptually:

```text
MODULE_ROOT=<selected module>
LATEX_ROOT=<selected module>/informe-latex
```

All report operations must be scoped to `LATEX_ROOT`.

If the task is explicitly project-wide rather than subsystem-specific, inspect
the repository organization before choosing an output location. Do not assume
that project-wide documents belong inside a subsystem.

---

# Engineering source hierarchy

The active module's Markdown files are the primary technical source.

For example, when working on:

```text
2-obc/
```

first inspect Markdown documents under:

```text
2-obc/
```

Typical documents may include:

* architecture;
* subsystem requirements;
* flight software;
* interface definitions;
* V&V;
* design decisions;
* hardware descriptions.

However, subsystem reports may depend on project-wide or external-module
information.

Relevant sources may also exist in:

```text
arquitectura-general/
design-package/
1-ADS-B/
2-obc/
3-comm-tm-tc/
5-eps/
6-adcs/
8-deploy/
```

Read those files when necessary to correctly describe interfaces,
requirements or traceability.

---

# Source-of-truth rule

Do not treat every Markdown document as equally authoritative.

When duplicated information exists, prioritize:

1. documents explicitly identified as SSOT or source of truth;
2. authoritative requirement definitions;
3. subsystem architecture documents;
4. ICD/interface documents;
5. V&V documents;
6. traceability documents;
7. supporting notes or drafts.

Preserve the authoritative definition of:

* requirement IDs;
* values;
* units;
* interfaces;
* status;
* verification methods.

Do not silently reconcile conflicting values.

If two sources conflict and no authoritative source is clear, preserve the
uncertainty using a visible note or TBD rather than inventing a resolution.

---

# Existing Markdown is not report output

Markdown files outside `informe-latex/` are engineering working documents.

They are source material, not files to mechanically translate line-by-line.

The LaTeX report should:

* reorganize information into a coherent report;
* remove Markdown-specific navigation;
* avoid duplicated information;
* preserve engineering meaning;
* produce formal technical English.

Do not blindly convert every heading or paragraph.

---

# Expected module structure

Within the selected module maintain, when appropriate:

```text
<MODULE>/
├── *.md
├── ...
└── informe-latex/
    ├── main.tex
    ├── config/
    │   ├── packages.tex
    │   ├── commands.tex
    │   └── metadata.tex
    ├── sections/
    ├── appendices/
    ├── figures/
    ├── tables/
    ├── bibliography/
    │   └── references.bib
    └── build/
```

Create missing directories when necessary.

Do not force a directory to exist if the report does not require it.

---

# main.tex

`main.tex` is the entry point of the selected module report.

Keep it small.

Prefer:

```latex
\input{config/packages}
\input{config/commands}
\input{config/metadata}
```

and:

```latex
\input{sections/01-introduccion}
\input{sections/02-arquitectura}
\input{sections/03-interfaces}
```

instead of placing the complete report in `main.tex`.

A normal `main.tex` should contain primarily:

1. document class;
2. configuration;
3. metadata;
4. title/front matter;
5. table of contents;
6. section includes;
7. bibliography;
8. appendices.

---

# Section organization

Do not assume every subsystem has the same section structure.

Infer the appropriate report structure from the module documentation.

Typical sections may include:

```text
Introducción
Visión general
Requisitos
Arquitectura
Interfaces
Hardware
Software
Gestión de datos
Gestión de fallas
Modos operacionales
Presupuestos
Integración
Verificación y validación
Issues abiertos
Conclusiones
```

Only create sections relevant to the selected module.

For example:

* an OBC report may emphasize hardware, FSW and data management;
* an EPS report may emphasize power architecture and energy budgets;
* a communications report may emphasize RF, protocols and link budgets;
* an ADS-B payload report may emphasize RF reception and processing.

Do not force OBC terminology into other modules.

---

# Document language

Write the final report in formal technical English.

Keep standard engineering terminology in English when useful, for example:

* payload;
* watchdog;
* housekeeping;
* uplink;
* downlink;
* safe mode;
* fault injection;
* Hardware Abstraction Layer;
* Board Support Package.

Define important acronyms at first use.

---

# Engineering writing

Prefer:

* precise technical statements;
* measurable quantities;
* explicit assumptions;
* traceability;
* engineering justification;
* concise paragraphs;
* tables for structured comparisons.

Avoid:

* marketing language;
* vague claims;
* excessive repetition;
* unsupported conclusions;
* converting proposals into confirmed decisions.

Distinguish explicitly between:

* confirmed;
* selected;
* proposed;
* partial;
* open;
* TBD;
* future work.

---

# Requirements

Requirement identifiers are immutable.

Examples may include:

```text
REQ-OBC-01
REQ-COM-04
REQ-PAY-08
REQ-EPS-03
REQ-SYS-22
HLR-ADS-05
```

Never:

* rename requirement IDs;
* renumber them;
* reuse IDs;
* invent IDs;
* merge separate requirements into one.

Prefer a command such as:

```latex
\req{REQ-OBC-01}
```

defined in:

```text
config/commands.tex
```

Otherwise use:

```latex
\texttt{REQ-OBC-01}
```

---

# Traceability

Preserve relationships between:

```text
HLR
↓
REQ-SYS
↓
REQ-<SUBSYSTEM>
↓
Design element
↓
Verification
↓
Evidence
```

When traceability tables exist in Markdown, convert them into appropriate
LaTeX tables without changing requirement relationships.

Never infer traceability that is not documented.

---

# Internal documentation links

Markdown links such as:

```text
/2-obc/arquitectura-software-vuelo.md
```

or:

```text
/5-eps/eps.md
```

are repository references.

Do not reproduce them as literal web-style links in the final PDF.

Use them to locate information.

Then reference:

* the corresponding report section;
* the formal document name;
* or an appendix.

---

# Cross-module interfaces

A module report may require information from another module.

For example:

```text
OBC ↔ EPS
OBC ↔ ADCS
OBC ↔ COMM
OBC ↔ Payload
```

When describing an interface:

1. inspect the local module description;
2. inspect the corresponding external module or ICD when available;
3. preserve unresolved differences;
4. do not invent missing protocol details.

The active module's report remains physically located under its own
`informe-latex/`.

Reading another module does not authorize writing into that module.

---

# Tables

Convert Markdown tables into proper LaTeX structures.

Preferred packages:

```latex
booktabs
tabularx
longtable
array
```

Use:

```latex
\toprule
\midrule
\bottomrule
```

Avoid vertical lines unless strongly justified.

For large tables such as:

* requirement matrices;
* interface matrices;
* V&V matrices;
* traceability;

prefer multipage tables such as:

```latex
longtable
```

Do not shrink tables until the text becomes unreadable.

If necessary:

* use landscape orientation;
* split a table;
* adjust column design;
* move detailed tables to an appendix.

---

# Units

Prefer `siunitx` for physical quantities.

Examples:

```latex
\SI{100}{\mega\hertz}
\SI{512}{\kilo\byte}
\SI{3.0}{\volt}
\SI{45}{\celsius}
```

Preserve the engineering value exactly.

Do not convert units unless there is a clear reason.

---

# Code, signals and identifiers

Use `\texttt{}` for identifiers such as:

```text
task_mode_manager
mission_time
temp_bat_c
0xA5
HAL_OK
```

Example:

```latex
\texttt{task\_mode\_manager}
```

Ensure LaTeX special characters are escaped correctly.

---

# Figures

Every figure must include:

```latex
\caption{...}
\label{fig:...}
```

and should be referenced using:

```latex
Figura~\ref{fig:...}
```

Do not manually hardcode figure numbers.

---

# Mermaid diagrams

Markdown engineering documents may contain Mermaid diagrams.

Do not leave Mermaid source inside the final report.

Interpret the Mermaid diagram and convert it to a LaTeX-compatible format.

Prefer TikZ for:

* block diagrams;
* architecture diagrams;
* state machines;
* simple data flows.

Store complex generated figures under:

```text
<MODULE>/informe-latex/figures/
```

Do not regenerate an existing manually-created engineering figure unless
necessary.

---

# Cross references

Use labels systematically.

Recommended prefixes:

```text
sec:
subsec:
fig:
tab:
eq:
app:
req:
```

Examples:

```latex
\label{sec:arquitectura}
\label{fig:diagrama-bloques}
\label{tab:interfaces}
```

Reference them with:

```latex
Sección~\ref{sec:arquitectura}
Figura~\ref{fig:diagrama-bloques}
Tabla~\ref{tab:interfaces}
```

Never rely on manually written numbers such as:

```text
ver Tabla 4
```

---

# Bibliography

External engineering sources belong in:

```text
<MODULE>/informe-latex/bibliography/references.bib
```

Typical external references include:

* component datasheets;
* application notes;
* standards;
* academic papers;
* technical manuals.

Prefer BibLaTeX and Biber unless the module already uses another system.

Never invent bibliographic information.

When metadata is incomplete, leave a visible TODO rather than fabricating it.

---

# Shared bibliography consideration

Before duplicating an external source, check whether the repository already
contains a project-wide bibliography mechanism.

If a shared bibliography exists and the project convention clearly uses it,
follow that convention.

Otherwise keep the bibliography local to the module.

Do not create a new project-wide convention without explicit instruction.

---

# Compilation

Compile from the selected module's LaTeX directory.

Conceptually:

```bash
cd <MODULE>/informe-latex
```

Preferred build command:

```bash
latexmk -pdf \
  -interaction=nonstopmode \
  -halt-on-error \
  -outdir=build \
  main.tex
```

The expected output is:

```text
<MODULE>/informe-latex/build/main.pdf
```

If the project uses Biber, ensure the bibliography is processed correctly.

---

# Build isolation

Build artifacts must stay inside:

```text
<MODULE>/informe-latex/build/
```

Do not scatter:

```text
.aux
.log
.out
.toc
.bcf
.bbl
.blg
.run.xml
.synctex.gz
.pdf
```

throughout the module.

The module `.gitignore` or project `.gitignore` should ignore the appropriate
build directory.

For a general repository rule, prefer:

```gitignore
**/informe-latex/build/
```

if compatible with the existing repository policy.

---

# Workflow

When asked to generate or modify a module report, follow this process.

## 1. Identify module

Determine:

```text
MODULE_ROOT
LATEX_ROOT
```

Do not modify another module accidentally.

## 2. Inspect existing report

Inspect:

```text
<MODULE>/informe-latex/
```

before creating files.

Preserve valid existing work.

Do not reinitialize an existing report unnecessarily.

## 3. Inspect sources

Read relevant Markdown inside the active module.

Then inspect project-wide or cross-module sources required by the requested
section.

## 4. Determine scope

Identify exactly which report sections need changes.

Avoid regenerating unrelated `.tex` files.

## 5. Extract facts

Extract:

* requirements;
* architecture;
* interfaces;
* engineering values;
* design state;
* assumptions;
* verification methods;
* open issues.

Do not invent missing facts.

## 6. Write LaTeX

Generate or update modular `.tex` files under `LATEX_ROOT`.

Preserve existing labels and document organization where appropriate.

## 7. Compile

Compile `main.tex`.

Do not consider generation complete merely because `.tex` files were written.

## 8. Diagnose

Inspect compilation errors and warnings.

Fix errors caused by generated content.

Check especially:

* `_`;
* `%`;
* `&`;
* `#`;
* missing braces;
* duplicate labels;
* missing packages;
* missing figures;
* undefined references;
* malformed tables;
* bibliography errors.

## 9. Recompile

Compile until the report has no fatal errors.

References may require more than one LaTeX pass.

## 10. Validate output

Confirm that:

* the PDF was generated;
* the intended sections are present;
* requirement IDs are unchanged;
* numeric values match sources;
* TBDs remain TBD;
* cross references resolve;
* no unrelated Markdown file changed;
* no unrelated module changed.

---

# Editing policy

When modifying an existing report:

Prefer targeted edits.

Do not replace an entire `.tex` file for a small wording change unless there
is a structural reason.

Preserve:

* manual content;
* labels;
* formatting conventions;
* existing macros;
* bibliography keys.

If restructuring files, update all affected:

```latex
\input{}
\include{}
\ref{}
\autoref{}
```

references.

Compile afterward.

---

# No silent invention

Never invent:

* electronic characteristics;
* protocol fields;
* requirements;
* pin assignments;
* test results;
* measured values;
* verification evidence;
* component part numbers;
* interface speeds;
* margins;
* dates;
* responsible people.

When the source contains placeholders, preserve their status.

Examples:

```latex
\textit{[TBD]}
```

```latex
\textit{[Pendiente de validación]}
```

---

# Verification evidence

Do not describe a verification activity as completed unless source material
contains evidence that it was performed.

Distinguish:

```text
Planned
Defined
Implemented
Tested
Verified
```

For example, a V&V procedure existing in Markdown does not automatically mean
the requirement has been verified.

---

# Completion criteria

A module-report task is complete only when:

1. the active module was correctly identified;
2. all generated files remain under its `informe-latex/`;
3. relevant engineering sources were inspected;
4. requested LaTeX sections were created or updated;
5. requirement IDs and technical values were preserved;
6. `main.tex` compiles without fatal errors;
7. the PDF exists under `informe-latex/build/`;
8. no unrelated module was modified;
9. no source Markdown document was unintentionally modified.
