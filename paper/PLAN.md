# Final paper build plan

Deliverable: `paper/Final_Paper.docx`, built on the lecturer template (`data/template.docx`; Letter, 1" margins, centred 16 pt title, bold section headings, 12 pt body).
Language (REVISED by user): **Bahasa Indonesia** for all prose, captions, figure labels, table headers, title. Template section headings (Abstract, Introduction, Related Works, Methods, Result, Discussion, Conclusion, References) and the abstract labels (Background/Objective/Methods/Results/Conclusion) are kept exactly as in the template. References stay in English (APA). Technical terms may stay English in italics (e.g. *topic modelling*). In text, say `Gambar @id` and `Tabel @id`. Decimal separator: use a dot as in the source data (0.78) consistently in text, tables and figures.

## Source of truth
- `data/facts.json` — every number the paper may use (parsed from the notebook output). No other numbers. Never invent data.
- `data/PENJELASAN_OUTPUT_V3.md` — author's explanation of every notebook output (insights, caveats, limitations, known mapping errors).
- `data/notebook_dump.txt` — notebook code + text outputs (hyper-parameters, pipeline).
- `data/RENCANA_UAS_6_SUMBER.md` — original research plan (RQs, rules, Trends protocol).
- `orig/*.png` — figures exported from the notebook (Indonesian labels).

## Paper content decisions
- Title: decided at the end (Indonesian), after the paper is written.
- Five portals (Kompas, CNBC Indonesia, detikInet, Suara, Liputan6), technology sections, 2026-01-01 .. 2026-11-16, 3,907 docs/portal after month-stratified balancing (19,535 total), k = 12 topics for every model, 15 models.
- RQ1 (main): which portal's agenda is most aligned with Indonesian public search interest (Google Trends, 30 fixed terms, monthly)? RQ2: which of LDA/NMF/BERTopic gives the most interpretable/coherent topics per portal.
- Template's mandatory "Comparison Method" table has P/R/F1 columns for a supervised task. Here the task is unsupervised topic modelling (no ground-truth labels), so Table 1 compares **LDA / NMF / BERTopic** on u_mass, topic diversity, outlier %, and mean Spearman rho. State explicitly in the text that P/R/F1 are not applicable. Do not fabricate P/R/F1.
- Honesty rules: report rho as a *tendency*, not proof (only 3 of 94 topics significant at q<0.05, 11 monthly points, last month partial). u_mass only comparable within a portal. Stability across seeds was NOT tested. Label sheet was not filled before seeing rho. Topic→term mapping is mechanical and sometimes wrong (3 documented cases). Three Trends terms (`kecerdasan buatan`, `keamanan siber`, `kripto`) are ~0 due to batch scaling. Stopword gaps (`dikutip`, `detikinet`, `utama`...) were found after the run.
- Note the real finding that LDA has the highest mean rho (0.120) though NMF has the best coherence/diversity — rho is computed on different mapped topic subsets per model (LDA 34 topics, NMF 33, BERTopic 27), so it is not a clean model ranking.

## Section markup (read by `build_docx.py`) — every section file uses ONLY this
- Body paragraphs separated by a blank line. Inline: `**bold**`, `*italic*`.
- Subsection heading: `## 1. Material` (numbering written by the author of the file). Sub-sub: `### Text cleaning`.
- Citation: `[@key]` -> `(Blei et al., 2003)`; `[@a; @b]` -> `(A, 2020; B, 2021)`; narrative `@@key` -> `Blei et al. (2003)`. Keys must exist in `refs/refs_*.json`.
- Figure: a single line `{{FIG fig_id | Caption text}}`. Caption without the "Figure N." prefix (auto-numbered in order of appearance). Refer to figures in text as `Figure @fig_id` -> auto-resolved number.
- Table: a line `{{TABLE tab_id | Caption text}}` followed immediately by a pipe table (header row, `---` row, body rows). Auto-numbered; refer to it as `Table @tab_id`. The comparison table id is `tab_compare`.
- Pseudocode / formulas: a fenced block ```` ```pseudo ```` ... ```` ``` ```` (monospace). Inline math: plain Unicode (ρ, ≥, ×); no LaTeX.
- No headings for the top-level sections (`Introduction`, `Methods`...) inside files; the assembler adds them.
- Lists: lines starting `- `.

## Citation keys (refs JSON schema)
`refs/refs_*.json` = list of objects: `{"key","cite_author","year","apa","doi_or_url","verified_via"}`
- `cite_author`: in-text author string, e.g. `Blei et al.`, `Grootendorst`, `Lee & Seung`, `Chen et al.`; `year`: int.
- `apa`: full APA-7 reference; italics marked `*...*`.
- Reference budget: >= 38 verified entries in total. All **published 2021–2026**, except at most 5 older ones, reserved for these exact keys: `blei2003lda`, `lee1999nmf`, `mccombs1972agenda`, `benjamini1995fdr`, `dieng2020etm`. BERTopic (`grootendorst2022bertopic`) and bge-m3 (`chen2024bgem3`) are recent and mandatory. NEVER fabricate; every entry must be checked against Crossref/arXiv/publisher page (record how in `verified_via`); drop what cannot be verified.

## Work split
Phase 1 (parallel): Figures | Refs+RelatedWorks A (topic modelling) | Refs+RelatedWorks B (agenda/Trends/news) | Methods | Results
Phase 2 (parallel, after refs exist): Introduction+Abstract | Discussion+Conclusion
Phase 3 (me): `build_docx.py` assemble -> docx -> render check (soffice -> PDF -> page images).

## Figure inventory (ids -> files in `paper/fig/`)
| id | file | content | source |
|---|---|---|---|
| fig_raw | fig_raw_monthly.png | raw article volume per month per portal | orig/raw_monthly_volume.png (as is, Indonesian already) |
| fig_flow | fig_flow.png | research methodology flowchart | new |
| fig_balanced | fig_balanced_monthly.png | docs/month/portal after balancing | facts.balanced_monthly |
| fig_funnel | fig_funnel.png | cleaning funnel per portal + N | facts.funnel |
| fig_length | fig_length_tokens.png | median chars + mean tokens per portal | facts |
| fig_terms | fig_top_terms.png | top document-frequency terms | orig/top_terms.png (crop title) |
| fig_eval | fig_eval.png | u_mass / diversity / outlier per portal×model | facts.model_eval |
| fig_wordcloud | fig_wordcloud.png | top-3 NMF topics per portal | orig/wordcloud_nmf.png (crop title) |
| fig_rho | fig_rho_portal.png | mean rho per portal×model | facts.agenda_summary |
| fig_heatmap | fig_rho_heatmap.png | max rho portal × Trends term | facts.rho_heatmap |
| fig_trend | fig_trend_nmf.png | topic share vs Trends (NMF) | orig/trend_nmf.png as-is |
