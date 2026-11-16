# Quotation correction and audit — 2026-11-16

E0177's original M1 quotation contained an incorrect postal code. It now includes
the full correct address. One additional difference was found in the broader
audit: E0201 capitalized a word that is lowercase in its source. Both are fixed.

## Scope and findings

The committed M1 evidence and source-check report at `1c07fe1` contain 172
evidence rows across 21 sources. **E0177 is the only row marked unreadable**:
the PDF had downloaded successfully, but text extraction required `cryptography`.
The other 171 committed quotations match their cached source text word for word,
allowing only differences in whitespace.

At the start of this follow-up, all 563 current M2 quotations had the normal
checker's `verified` status across 51 readable sources. A stricter comparison
of every quotation found one capitalization mismatch, E0201. E0177 at that point
contained a correct shorter excerpt ending at `QC`; it omitted the postal code.
That M2 shortening did not correct the erroneous postal code in the original
M1 quotation. This follow-up restores the complete address excerpt.

| Evidence | Difference found | Correction |
| --- | --- | --- |
| E0177, committed M1 | `H4S 2A1` was not the PDF's text | Use `H4S 0B9` in the full address excerpt |
| E0201, current M2 before this audit | `CIM Group’s Interest` changed the source's capitalization | Use `CIM Group’s interest` |

There were no other word-for-word discrepancies in those comparisons. The
retained historical report and current report define the available history;
reports from every intermediate run were not archived. Checking the entire
current ledger covers all surviving quotations, regardless of their earlier
checker status. Cached failed HTTP/transport responses are not cited by any
current evidence row.

## E0177: exact PDF excerpt

The [Régie du bâtiment du Québec register](https://www.rbq.gouv.qc.ca/fileadmin/medias/pdf/equipements-petroliers/titulaires-permis-equipements-petroliers-region-06.pdf#page=16)
was read from the existing downloaded bytes. Page 16 of 54 was also rendered
locally and visually checked. The quotation is:

> Cologix - MTL8 7350 rue Frederick-Banting Montréal QC Canada H4S 0B9

The PDF splits the excerpt over four lines. Its printed update date is
2026-11-09; the downloaded snapshot was accessed on 2026-11-16. This is a
transcription correction, not evidence that the facility changed its address.

## Preferred company evidence for city and province

[Cologix's own MTL8 page](https://cologix.com/data-centers/montreal/mtl8/)
states:

> 7350 Frederick-Banting Street, Montréal, Québec

E0572 supports `city = Montréal`; E0573 supports `province = QC`. The official
facility page is now the preferred location source in P002's notes, with E0177
retained as supplementary regulator evidence. Its publication date is blank
because no publication date is shown. `company_page` distinguishes this source
from a press release. P002's obsolete claim that the PDF cannot be extracted
has been removed.

## Method and final results

- Re-extract text from cached source bytes using pypdf for PDFs and the existing
  visible-text extractor for HTML; do not rely on previously saved `.txt` files.
- Collapse whitespace only for this audit. Preserve capitalization, accents,
  punctuation and digits. Require a literal substring; no fuzzy matching and
  no lowercasing. The ordinary checker still uses its specified normalization.
- Reuse dated snapshots. Only the newly added Cologix facility page required
  a new fetch, using the project User-Agent, robots checks and request spacing.
- Final strict result: **565/565 evidence rows match**, representing **253
  distinct URL/quotation pairs across 52 source URLs**. No source in the current
  ledger fails extraction; no word-for-word mismatch remains.
- `make sources`: **565 verified, 0 manual-check rows**. `make check`: validator
  passed and **114 tests passed**. Projects remain **40** and deals remain **17**.

Text presence does not establish whether the quote supports the field's
interpretation, whether a business fact is still current, or whether different
transaction amounts are comparable. This audit does not claim fresh downloads
of all sources or a complete historical record of every intermediate edit.
