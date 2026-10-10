DOI audit: all 27 verified, and the year discrepancies explained rather than "fixed"

WHAT THE AUDIT CHECKED, AND WHY THE CHECKER IS NOT THE MATCHER

Twenty of the twenty-seven DOIs were attached by automated matching, and that matching had already been
shown to produce wrong answers: an earlier attempt assigned a book chapter to the Lewis et al. paper at
a title similarity of 1.00 and a network-intrusion paper to the Carlini robustness paper at 0.75. So
the matcher cannot validate its own output. Each DOI was therefore resolved through OpenAlex, which
reports what the identifier actually points to, and the returned title and first author were compared
against the entry.

RESULT: 27 of 27 CORRECT

Every DOI resolves to a work whose title matches its entry and whose first author matches the entry's
first author. No wrong DOI remains, and nothing was unverifiable.

THREE FALSE ALARMS, FROM A PARSER RATHER THAN THE DATA

Entries [2], [6] and [11] were flagged initially, because OpenAlex returned the first author as "wei",
"xuyang" and "yinuo" against entries naming Zou, Wu and Liu. The cause was this script: OpenAlex stores
some names as "Surname, Given" and others as "Given Surname", and taking the last token as the surname
fails on the first form. Reading the raw records showed "Zou, Wei", "Wu, Xuyang" and "Liu, Yinuo", so
all three were correct and the parser was wrong. It now reads the part before the comma when a comma is
present.

ELEVEN YEAR DIFFERENCES, LEFT ALONE DELIBERATELY

Eleven entries carry a year that differs from the year on the DOI record, in both directions. They are
not errors, and changing them on this evidence would introduce errors:

  * [2] and [6] are preprints dated by their arXiv posting and cited as the later published version, so
    the entry year is the date of the version being cited while the DOI record describes the preprint.
    POISONEDRAG is arXiv 2024 and USENIX Security 2025; the entry cites the latter and the DOI year
    reflects the former.
  * [3], [4], [10] and [15] are proceedings and journal papers whose DOI year is later than the entry
    year, which is the normal pattern when an entry is written from a preprint and the DOI records the
    version of record.
  * [26], [27], [29], [30] and [31] are IP&M articles whose DOI year is EARLIER than the entry year.
    For an Elsevier article the DOI often records the online-first date while the entry year is the
    issue year, and for these the volume and issue are stated in the entry, so the entry year is the
    one a reader will find on the issue. Changing it to the DOI year would make the entry disagree with
    its own volume and issue.

The rule applied is therefore that the year of record stands where the entry cites a specific volume and
issue, and where a preprint and a published version differ the entry keeps the version it cites. Each
case is a date-of-record question rather than a correctness question, and it is recorded here so a
later pass does not "correct" them into disagreement with their own volume numbers.

WHAT THIS DOES AND DOES NOT ESTABLISH

It establishes that no DOI in the reference list points at the wrong paper, which is the failure that
mattered and the one the automated matching could have produced silently. It does not establish that
every entry's bibliographic detail is right in every other respect: page ranges, volume numbers and
issue numbers were carried from the publishers' deposits during enrichment and have not been checked
against the articles themselves.
