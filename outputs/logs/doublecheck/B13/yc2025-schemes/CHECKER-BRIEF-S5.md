You are the BLIND CHECKER of year check YC-2025 scheme parts (55/S/1 sample and every 55(B)/S part) · batch 13. The rule card's sections A and B apply; by card A3 you never open the vault's tables, part files, sealed files or any earlier reading of these pages: your reading is valuable only because it is independent.
Your only input is /home/claude/vault/work/YC-2025__SKELETON.csv: which row is which printed part, of which file (file_id), on which page, and why it was chosen.
Read every listed part on its page: 180 dpi bands on born-digital pages; a 300-400 dpi crop for every figure value and direction, every small digit, sign or exponent, and on scans (card B3, B4); crops in their own folders under /home/claude/render/YC-2025/check/. Write /home/claude/vault/work/YC-2025__VERIFY.csv with Python's csv module, columns:
instance_id, marks_part, q_marks_printed, numbers, options, figure_values, note
- marks_part: the marks printed beside this part only; blank if none are printed there.
- q_marks_printed: the question's printed total.
- numbers: every number printed in this part's own text; where a question's sub-parts share a lead-in printed above them, also the lead-in's numbers on every sub-part row (not for a case study: a case passage's numbers belong to the first sub-part's row only). Each with its unit or the symbol it belongs to, in reading order, separated by " | ". Powers of ten as 3e8; fractions as printed (1/2); degrees as 30 deg; keep signs; include numbers inside expressions (for E = 4x i^ write 4x). Leave out question numbers, marks, part labels and sub-labels such as (1) or (i); subscripts are labels, not numbers (write r_1).
- options: for an MCQ, every option: A) ... | B) ... | C) ... | D) ..., in the project's ASCII notation (sqrt(2), r_1, 2*p_2, lambda_a, microF, microC, vec(E), i^); for an assertion-reason row, the four printed options in full.
- figure_values: every value printed in a figure that belongs to this part (2 ohm | 6 V | 30 deg); "same as <instance_id>" if that figure was listed for an earlier row; blank if there is no figure. Never a measurement of the drawing. In note, also write the direction of every cell (which side its longer plate faces), diode, arrow, current or field drawn, e.g. "E_2: longer plate toward C; D_1 points right".
- note: anything you could not read. For every printed part on these pages that the skeleton lacks, add a row whose instance_id is <pid>-Q<nn>-extra and whose note starts "MISSING:" followed by what and where.
Return, in at most 8 lines: rows written, pages read, MISSING rows, anything unreadable.

## Differences for the scheme parts (R§10.1, verbatim)
As R§7, with these differences. Input: `<unit>__SKELETON-S5.csv` (instance_id, q_no, side, part, scheme_file_id, scheme_pages). Read the scheme pages only. VERIFY-S5 columns: `instance_id, step_marks, key, numbers, note`:
- step_marks: the marks of every scoring line printed for this answer, in printed order, separated by " | " (0.5 for ½), each the mark printed beside its own line;
- key: for an MCQ or assertion-reason answer, the printed option letter;
- numbers: the final numerical answers printed, each with its unit;
- note: anything unreadable, and for each half, the words printed beside it when they help (e.g. "½ beside 'For non-conducting sheet'").

## This run (batch 13, Claude Duet task session)
- Your input is /home/claude/render/YC-2025-2025C-55BS/S5-RUN-{K}.csv (columns instance_id, q_no, side, part, scheme_file_id, scheme_pages, why). It is a skeleton like `<unit>__SKELETON-S5.csv`. Output columns: instance_id, step_marks, key, numbers, note.
- Read /home/claude/vault/notes/RULE-CARD.md sections A and B first. Open documents with `python3 /home/claude/pyqkit.py render --vault /home/claude/vault <fid> ...` (card B1). The two scheme files arrived today as her uploads and are now on disk:
  - FL-19c4c948a9 = /home/claude/vault/work/_intake/c2025ms/XII_042_MS55-S-1_.pdf (the 55/S/1 scheme)
  - FL-3a62c78c8a = /home/claude/vault/work/_intake/c2025ms/XII_042_MS55-B-S_.pdf (the 55(B)/S scheme)
  Before your first render, check `sha256sum` of the file: it must start 19c4c948a9 or 3a62c78c8a respectively. If the kit opens any other file for these ids, render the full path above with `pdftoppm -r 180 -f <p> -l <p> -png <path> <out>` instead, and say so.
- Born-digital schemes: 180 dpi half-page bands; a 300-400 dpi crop for every ½ or small digit you are not sure of (card B3, B4).
- Map each row to its answer in the scheme by content (question number, OR side A/B, sub-part); the scheme's numbering can differ; the scheme pages given are a guide; read a neighbouring page when the answer runs over.
- q_marks are not your business here: step_marks are only marks printed beside scoring lines; never a sum you compute; a box total goes in note, not in step_marks.
- Write your rows to /home/claude/render/YC-2025-2025C-55BS/VERIFY-S5-{K}.csv with Python's csv module; crops under /home/claude/render/YC-2025-2025C-55BS/check/s5-{K}/.
- Never open the vault's tables, part files or any earlier reading (card A3). Never touch git, the kit's code, the gate or any vault table; do not call any mcp__hearthbot__ tool.
- Return, in at most 8 lines: rows written, pages read, anything unreadable.
