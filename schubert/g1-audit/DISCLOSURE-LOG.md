# Schubert G1 audit and Phase III freeze: disclosure log (append-only)

Purpose: record changes in who has been given this material, as dated entries. Statements inside the frozen Phase III package describe its status when it was created and are not edited. Entries are added below; none is removed or rewritten. This file lives outside `schubert/g1-audit/phase3-freeze/` and is not covered by that directory's `SHA256SUMS`.

Frozen reference, unchanged by this log: the directory `schubert/g1-audit/phase3-freeze/` (106 files, `SHA256SUMS` as committed, revision 2 of 2026-12-10), baselines `thinkthoughts/rlt` @ `ef4a99aa58a9c7a94dca1befa6a72db6a81031de` and `TOTOGT/schubert-verification` @ `74c942e63247e06987d792012dfb4d828196ead9`.

## 2026-12-10 — Subsequent disclosure

2026-12-10 — Subsequent disclosure: Following creation of the frozen Phase III deposits, the relevant materials were shared with Dan Hawkley and Robin Langer. The original non-disclosure statement reflects the status at the time of deposit.

Statements this entry qualifies (left unchanged; the first two are inside the frozen package):

| File | Statement as written at deposit | Status at deposit |
|---|---|---|
| `phase3-freeze/README.md` (line 3) | "Nothing in this directory was sent to anyone by the author of the audit" | accurate then |
| `phase3-freeze/reports/SCHUBERT-LITERATURE-DEPENDENCY-AUDIT.md` (line 3, section 6) | "nothing sent to anyone"; "Prioritized list for Robin and Dan (draft, not sent)" | accurate then |
| `phase3-freeze/reports/SCHUBERT-PHASE-II-CORRESPONDENCE.md` (line 3, section 10) | "no contact"; "Concise technical note for Robin and Dan (draft; not sent)" | accurate then |
| `README.md` in this directory and the two unfrozen copies of the Phase I and II reports | "report only"; same statements as above | accurate then |

These statements should be read together with this entry. They are not changed in place, so the frozen artifacts and their checksums stay as deposited.

### Details of the sharing: PENDING CONFIRMATION

The record available when this entry was drafted establishes the date and the two recipients only. Each field below is pending confirmation by the owner. Nothing has been inferred.

| Detail | Status |
|---|---|
| Recipient: Dan Hawkley | received on 2026-12-10 (as stated by the owner); items pending confirmation |
| Recipient: Robin Langer | received on 2026-12-10 (as stated by the owner); items pending confirmation |
| Which items: the Phase III freeze archive; `phase3-freeze/` as a directory; the technical note for Robin and Dan (Phase II report, section 10); the prioritized list (Phase I report, section 6); other | pending confirmation |
| Channel (email, message, repository link, other) | pending confirmation |
| Time of day and time zone | pending confirmation |
| Whether each recipient received the same items | pending confirmation |
| Archive checksum or commit identifier supplied with it, if any | pending confirmation |

### What this entry does not say

- It does not say that either recipient has reviewed, run, endorsed, verified or accepted any part of the package. No review result from either is recorded in this repository.
- It does not change any audit conclusion. G1 (`GeomIdW`) remains UNRESOLVED; Theorem 1.1(a) remains conditional on it; no unconditional verification is claimed. The literature dependencies remain unverified against primary texts as stated in the reports.
- It does not alter the frozen artifacts, the checksums, the replay instructions (`reproduce/replay.sh`) or the provenance recorded in `BASELINES.md`.

## 2026-12-10 — Details recorded from the owner's messaging threads

Entry added 2026-12-10. It appends to, and does not replace, the entry above. Source: the owner's pasted LinkedIn message threads with Dan Hawkley and with Robin Langer. Day labels in those threads ("Tuesday", "Wednesday", "Today") were converted to dates with "Today" = 2026-12-10, so Wednesday = 2026-12-09 and Tuesday = 2026-12-08. Times are as displayed in the owner's client; the time zone is not shown. The Robin excerpt carried times but no day label for the first two messages; they are listed with the same times and marked accordingly.

Correction of the date in the entry above: the two messages that gave the recipients the Phase III summary and the audit link are timestamped Wednesday, i.e. 2026-12-09 (10:13 PM), not 2026-12-10. The entry above is left as written; this entry supersedes its date for those messages.

| Date and time (as displayed) | Recipient | Channel | Content shared, as shown in the thread |
|---|---|---|---|
| 2026-12-09, 12:31 AM | Dan Hawkley | LinkedIn message | Link to `TOTOGT/schubert-verification` (v9) and to `TOTOGT/dm3-lab-reciprocal-verification`; list of files to review; request for permission to redistribute `IdealRows.lean` (no answer appears in the excerpt) |
| 2026-12-09, 10:13 PM | Dan Hawkley (also addressed to Robin Langer in the text) | LinkedIn message | Phase III completion summary (`geomIdW_iff_count`, `geomIdW_unique`, 54 compilation steps, 68 cases, 928 evaluations, zero mismatches, "no counterexample identified", G1 outstanding) and the link to the `schubert-g1-audit` branch, path `schubert/g1-audit`, of `TOTOGT/geometry` |
| 9:18 PM and 10:13 PM (day label not shown in the excerpt) | Robin Langer | LinkedIn message | Same audit link ("The audit is now at ...") and the same Phase III summary text |
| 2026-12-10, 6:57 AM, resent 2:02 PM | Robin Langer | Email from the company address | Content not shown in the thread; owner to confirm |
| 2026-12-09, 7:42 PM to 8:43 PM | Dan Hawkley | LinkedIn message | The owner asked Dan to send his materials by email and supplied the company address. This is inbound material from Dan, not a disclosure by the owner |

What this establishes: the audit branch link and the Phase III summary were delivered to Dan Hawkley and Robin Langer by LinkedIn on 2026-12-09, before revision 2 of the frozen package is dated (2026-12-10). The link points to a branch, not to a commit; which commit the branch showed at that time is not recorded and is PENDING CONFIRMATION. Whether the frozen `phase3-freeze/` directory itself, its archive or its checksums were given to either recipient is not shown and is PENDING CONFIRMATION.

Still PENDING CONFIRMATION: the content and attachments of the 2026-12-10 email to Robin; whether Robin's thread messages carry the dates 2026-12-09; the commit the audit branch pointed to when each message was sent; any other channel; any answer on `IdealRows.lean` redistribution.

Separate record, not a disclosure of this material: on 2026-12-10 both Dan Hawkley (4:11 PM) and Robin Langer (4:08 PM, "Sure") agreed to the owner sharing their contact details with a customer introduction arranged through a third-party introducer. That is permission to share contact details. It is not a review, endorsement or verification of any part of the package. Neither person's contact details are stored in this repository.

This entry does not say that either recipient has reviewed, run, endorsed or accepted any part of the package. Dan Hawkley's thread records, for the separate Euler 1747 pilot, that both mathematical layers remain BLOCKED pending outstanding requirements; that is a different package and is not summarised here beyond that fact.

## 2026-12-10 — Sequence of events against repository timestamps

Entry added 2026-12-10. It appends to the entries above; none is rewritten. It places the messaging events next to the commit timestamps of this repository. Commit times are author dates in UTC. Message times are as displayed in the owner's client; they are treated here as US Eastern (UTC-5), which is an assumption pending confirmation.

| UTC | US Eastern (assumed) | Event | Source |
|---|---|---|---|
| 2026-12-10 02:15 | 2026-12-09 21:15 | Commit `ce241b3`: Phase I/II audit, "report only" (README says nothing sent to collaborators) | git history |
| 2026-12-10 02:18 | 2026-12-09 21:18 | LinkedIn message to Robin Langer: "The audit is now at" the `schubert-g1-audit` branch link | owner's thread |
| 2026-12-10 03:13 | 2026-12-09 22:13 | LinkedIn message to Dan Hawkley and Robin Langer: Phase III completion summary and the audit link | owner's threads |
| 2026-12-10 03:18 | 2026-12-09 22:18 | Commit `3dda1bc`: Phase III freeze added | git history |
| 2026-12-10 03:28 | 2026-12-09 22:28 | Commit `17fa786`: freeze `SHA256SUMS` regenerated after a heading change | git history |
| 2026-12-10 06:41 (local -05:00) | 2026-12-10 06:41 | Merge of pull request 15 (`68ec8ec`) into main | git history |
| 2026-12-10 11:57 | 2026-12-10 06:57 | Email to Robin Langer from the company address (resent 14:02 Eastern); content not recorded | owner's thread |

Consequences, stated as the records show them:
- The "report only / nothing sent to collaborators" statements were accurate when `ce241b3` was authored and ceased to be accurate about three minutes later.
- The Phase III summary was sent about five minutes before the frozen package was committed, and before its checksums were regenerated. What the recipients were sent was a link to a branch; the frozen revision (`17fa786` and the merge `68ec8ec`) is later. The frozen package was therefore not part of what the 2026-12-09 messages delivered, unless the owner confirms otherwise.
- The wording of the first entry in this file ("following creation of the frozen Phase III deposits ... shared") is not supported for the 2026-12-09 messages. It remains as written, and this entry controls.

PENDING CONFIRMATION: time zone of the message times; when the branch was pushed (a push after 22:13 Eastern would mean the linked branch did not yet show the freeze); contents and attachments of the email to Robin; whether the frozen package or its checksums were given to either recipient on any date.

## 2026-12-10 — Classification of what was shared

Entry added 2026-12-10. Repository identity: the frozen Phase III package and this log belong to `TOTOGT/geometry` (remote `https://github.com/TOTOGT/geometry.git`; branch `schubert-g1-audit` at `17fa786`, merged to `main` as `68ec8ec`). The repository `TOTOGT/DM3-lab` does not contain `schubert/g1-audit` and is not the location of this package.

| Kind of item | Evidence of sharing | Relation to the freeze |
|---|---|---|
| Link to `TOTOGT/schubert-verification` (v9) | Message to Dan Hawkley, 2026-12-09 00:31 (Eastern assumed) | Before the Phase III freeze; unrelated to it |
| Link to the `schubert-g1-audit` branch (`schubert/g1-audit`) | Messages to Robin Langer at 21:18 and to Dan Hawkley and Robin Langer at 22:13 on 2026-12-09 | Before the freeze commit `3dda1bc` (22:18 Eastern); the branch then held the report-only audit. Whether any push occurred between 22:13 and 22:28 is PENDING CONFIRMATION |
| Text summary of Phase III results | Message at 22:13 on 2026-12-09 | Five minutes before the freeze commit; a description of results, not the package |
| The frozen package (`phase3-freeze/`, its `SHA256SUMS`, `replay.sh`) | No message in the threads supplied delivers it; it became reachable by branch from 22:18 and on `main` from the merge on 2026-12-10 06:41 Eastern | Not shown to have been sent before the freeze. Any later sending is PENDING CONFIRMATION |
| Email to Robin Langer | 2026-12-10 06:57 (resent 14:02) | After the freeze commit; contents unknown |

Therefore the disclosures are not all "subsequent to the freeze": the repository links and the summary preceded it; only the email falls after it, and the frozen package itself is not shown to have been sent by any channel. The first entry's wording describes the owner's dictated statement and is not corrected in place.
