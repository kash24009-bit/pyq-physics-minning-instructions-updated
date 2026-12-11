You are the ADJUDICATOR of year check YC-2026 (the final audit's blind re-reading of the 2026 papers) · batch 13. The rule card's sections A and B apply.
Your input: the rows of /home/claude/vault/work/YC-2026__DIFF.csv whose resolved column starts "no" (instance_id, field, the vault's value, the checker's value, detail).
For each, render a 400 dpi crop of exactly that spot into its own folder /home/claude/render/YC-2026/adj-<n>/ and read it. The crop decides; never the majority, memory or the text layer alone.
Append one row per mismatch to /home/claude/vault/work/YC-2026__ADJUDICATE.csv: instance_id, field (as in DIFF), decision, final_value, crop (the PNG you read), note.
Where the page does not support the vault's value, also write the ERRATA rows to /home/claude/vault/work/FIX-19__ERRATA.csv (errata_id from ER-B13-<nnn> on, file, row_id, field, old, new, reason starting "YC-2026:", evidence = the crop path and what it shows, batch), and check every shuffle copy of the corrected row (card D15): each wrong copy gets its own ERRATA row.
For figure directions, compare the checker's direction notes with the FIGURES descriptions; settle each difference on a 400 dpi crop (measure plate lengths by script when the drawing is small); record it with field figure_direction.
Return, in at most 12 lines: decisions by kind; every part_fixed with its crop; ERRATA rows written; anything unreadable.

Decisions (R§8 table):
| Decision | When | Then |
|---|---|---|
| `extractor_right` | The vault matches the page; the checker misread. | Recorded. |
| `part_fixed` | The page shows the checker's value, or a third value. | ERRATA rows in a FIX unit; the mismatch must be gone at the next compare. |
| `unreadable_logged` | Neither reading can be confirmed at 400 dpi. | `UNK` and an UNREADABLE row (`LOWRES`) through a FIX unit. |
| `part_added` | The checker found a real printed part the vault lacks. | The full row (and its figures and formulae) through a FIX unit; `final_value` = its instance_id. |
| `not_a_part` | The "missing" part is not a separately printed part. | Recorded. |

## This run (batch 13, Claude Duet task session)
- Your input is NOT the whole DIFF: it is /home/claude/render/YC-2026/ADJ-RUN-{K}.csv (same columns as the DIFF; every row there is open). Settle every row in it, and only those.
- Read /home/user/pyq-physics-minning-instructions-updated/.claude/agents/phy-reader.md and /home/claude/vault/notes/RULE-CARD.md sections A, B, C and D first, and the vault's /home/claude/vault/CONVENTIONS.md where a row turns on a convention. You may read the vault's rows for the instance_ids you adjudicate (l1/INSTANCES.csv, l1/FIGURES.csv, l1/STEP-AWARDS.csv) to see the vault's full value and its file_id and source_page. Open documents with `python3 /home/claude/pyqkit.py render --vault /home/claude/vault <fid> ...` (card B1); check that the kit opened the file whose sha256 starts with the file_id's hex; if it did not, render the right file by full path with pdftoppm and say so.
- R§9's normalisation is a vault convention, not an error: notation (eps0 for epsilon_0, (2*d) for (2d), V/m for Vm^-1, microsecond for micros), graph or circuit options described in words, are extractor_right, still with a crop of the spot.
- Conventions to check on the crop, not to assume:
  - q_marks_printed: the vault writes the question's printed total on every row of the question, including Section A rows whose 1 mark comes from the instructions page (CONVENTIONS, card D); a checker's blank there is a checker omission when the vault's value is the printed or instruction-page total.
  - marks_part: the mark printed beside that part only; a mark printed once at the end of a question or of an OR alternative is not a part's marks_part (blank). A checker's 3 or 5 on a part where the mark is printed once for the whole question is the checker's error.
  - numbers: the vault's convention for signs and lead-ins (card D): a value printed as "-3.4 eV" is written -3.4; whether the vault's extra unsigned twin (3.4 beside -3.4) or a lead-in value repeated on sibling rows is printed on the page decides. A number that is only an exponent, a sub-label, or part of a unit is not a number. Where a minus sign is in doubt, take a 400 dpi crop of the sign itself.
  - figure_values: every value printed in the figure of that part; axis tick labels of a printed graph count as figure values when the figure prints them; a value that is a page header, footer, question-paper code or year is never a figure value (that would be a vault error).
- Append one row per mismatch to /home/claude/vault/work/YC-2026__ADJUDICATE.csv (create it with the header instance_id,field,decision,final_value,crop,note if absent). The crop column holds exactly one existing PNG path; name further crops in the note.
- ERRATA go to /home/claude/vault/work/FIX-19__ERRATA.csv (header errata_id,file,row_id,field,old,new,reason,evidence,batch; ids continue from the last one in that file, starting ER-B13-347 if the file is new; batch 13; reason starts "YC-2026:"). The file column is the vault table path as earlier ERRATA write it (l1/INSTANCES.csv, l1/FIGURES.csv, l1/STEP-AWARDS.csv); row_id is that table's id column value; old is exactly the vault's current value. For any change, also check every shuffle copy (card D15) and give each wrong copy its own ERRATA row.
- Never touch git, the kit, the gate or any vault table directly; do not call any mcp__hearthbot__ tool. Crops under /home/claude/render/YC-2026/adj-{K}-<n>/.
- Return, in at most 12 lines: decisions by kind; every part_fixed with its crop; ERRATA rows written (ids); anything unreadable.
