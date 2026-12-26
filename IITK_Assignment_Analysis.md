# IIT Kanpur Applied AI Developer internship · Vaidh

**Candidate planning guide | 24 December 2026 IST | Deadline 25 December, 11 AM IST**

The assignment asks you to build a local tool that lets a lawyer trace a conclusion back to the exact source, even after a document changes. The strongest demonstration is a chain of evidence. Start with the petition, find authorities on both sides, compare the payment accounts, change the reply, then switch clients and repeat the same invoice question. A reviewer should be able to inspect every step.

This is a study and implementation plan. The measurements below describe the supplied data. They are not model results or a submission report. The brief publishes no points, selection cutoff or target accuracy. Priorities here reflect dependencies, effort and the stated interview checks.

**Primary materials** · [13-page brief](Applied_AI_Student_Pack/Applied_AI_Student_Pack/Applied_AI_Assignment.pdf) · [README](Applied_AI_Student_Pack/Applied_AI_Student_Pack/README.md) · [Exact inputs](Applied_AI_Student_Pack/Applied_AI_Student_Pack/data/required_inputs.json) · [Data formats](Applied_AI_Student_Pack/Applied_AI_Student_Pack/DATA_FORMAT.md) · [Scenario checks](Applied_AI_Student_Pack/Applied_AI_Student_Pack/data/scenario_checks.json)

## 1. How to spend the remaining time

At 1 AM IST on 24 December, about 34 hours remained. The five days on the cover describe the original window. Aim to have the links ready by 9 AM on the 25th. The following is an ambitious schedule, with a sleep break and a submission buffer. Adjust it if downloads or training take longer.

| IST | Work | Evidence to save before moving on |
|---|---|---|
| 24 Dec, 1–2 AM | Check English and Hindi OCR, compact encoder download and a tiny meeting training batch. Fix the schema for citations, saved runs and data splits. | A prediction from the initial model, proof that trainable weights change, a page render and extraction. |
| 2–8 AM | Rest. If ready, leave a tested local preparation job running. | A log with progress and recoverable checkpoints. |
| 8–11 AM | Build the source viewer, scoped uploads, immutable versions, extraction and comparison. Start the meeting training run after validating the split. | One clickable amount, identical upload check, v1/v2 comparison, initial model snapshot. |
| 11 AM–2 PM | Build passage indexes and the question screen. Start dense encoding early. Derive a question from the petition. | Both coverage checks, filtered rankings, one automatically cited answer. |
| 2–6 PM | Read the six proposed cases below, write and check pairs, run validation and freeze both rerankers. | Checked rows with reasons, family split, validation scores, chosen run, final model files. |
| 6–9 PM | Finish claim checks and minutes, connect the small graph to answers. | All nine decisions, role reports, traceable actions and a real graph path. |
| 9–11 PM | Run frozen comparisons, benchmark one change and test privacy, revision and failure. | Per-query results, aggregate tables, resource measurements and test traces. |
| 11 PM–5 AM | Rest or use part of this buffer for overruns. | Keep a working copy intact. |
| 25 Dec, 5–9 AM | Test clean startup, finish README and report, record video, handwrite and scan, verify links. | Three accessible files, submitted form and confirmation. |

**First things to cut if behind** are styling, hosting, a chat model, a graph database, extra annotations above the minimum and extra metrics. Extractive answers, rule-based claim checks and an in-memory graph are allowed. If a required part remains unfinished, keep the reproducible baseline and document the gap. The brief explicitly credits partial work and explained negative results.

## 2. What the supplied files actually contain

I compared the extracted pack with the ZIP and checked every manifest size and SHA-256 digest. All 133 files match the archive. The manifest covers 132 files and excludes itself. Use the inner directory containing the PDF and README as the pack root. No starter app, trained weights, prepared indexes or checked reranker training rows are included.

| Check | Observed | Consequence |
|---|---|---|
| Clean legal text | 241 judgments and 3 statute extracts, all English. Exactly 1,000,000 whitespace words. Shortest 311, longest 22,745. | Index all 244 in both search methods. Hindi OCR is a separate requirement. |
| Case split | 201 train, 30 dev, 10 public evaluation, 3 shared statutes. The 10 evaluation judgments cover 9 families. | Block by family and check the text itself. Two Maula Bux records share a family. |
| Retrieval references | 11 query-to-passage links, 10 distinct source spans. All hashes and offsets matched. Q04 also supplies one of Q10's two spans. | Q10 can retrieve one side first and still miss half the checked evidence. |
| Meetings | 100 source files, 59,570 words. All 4,546 labelled spans matched their transcript slices. Client A has 45 spans across 12 turns. | Predict one role per supplied span. Keep the entire meeting in its assigned split. |
| Repetition | Lowercasing and collapsing whitespace gives 2,785 distinct texts among 3,893 train spans. Nine of the 337 evaluation spans also occur in train under this check. | Keep the official splits. Discuss repeated wording and limited generalisation. |
| PDF extraction | The two scans returned zero native characters. Hindi statute page 2 returned 3,041 characters with visible substitutions. All nine supplied claim evidence slices aligned using the tested PDF text extraction or corpus text. | A nonempty text layer can still be wrong. Record the extractor and preserve offsets. |

The system reported an NVIDIA T600 Laptop GPU with 4 GiB VRAM. The default Python environment contained Streamlit and scikit-learn. I did not find PyTorch, Transformers or sentence-transformers there, or a Tesseract executable on PATH. Other environments may differ. Use a clean project environment and test one small batch before committing to GPU training. CPU is allowed. Avoid running two large model jobs on the GPU simultaneously.

## 3. One app with shared evidence

Use four views in a simple local UI. **Sources** shows uploads, versions, page images, text and entities. **Research** shows the two question inputs, rankings, answer, graph switch and path evidence. **Client review** contains the comparison, claim decisions and predicted minutes. **Evaluation** shows saved runs and the failure demonstration with private results scoped to the selected matter.

Give each citation a scope, document ID, immutable version or text hash, source representation, page when available, and a start and end offset. Use zero-based Unicode character positions with the end excluded. Resolve the exact quote from that version. Keep a separate pointer to the current response. Replacing the pointer must leave old citations intact.

Keep the original text unchanged. Derive a separate search representation for spacing, case and ligatures such as “certiﬁcate”. Map matches back to the original before displaying them. Use the supplied page maps for statutes, the clean text viewer for judgments, and transcript offsets for meeting evidence. A citation to a document title alone is inadequate.

### Task 1 · Files and source accuracy · page 2

- Process physical page 31 of the English Contract Act, page 2 of the Hindi Contract Act, page 1 of each controlled scan and all five one-page client files. That is nine pages. Keep the other statute pages available to open. Both controlled scans require actual OCR.
- Compare rendered text with extraction. In my check the Hindi page displayed “वह करार” while native extraction returned “िह करार”. Test Hindi OCR on this page and inspect it visually. Check amounts and negations in both languages. Preserve raw outputs and flag unresolved differences.
- Extract names, amounts, dates and law references with clickable evidence. Use the two controlled scans for character error rate, which avoids creating extra entity labels. Apply identical declared Unicode and whitespace normalisation to both sides. Report edit distance divided by reference character count per page, sample size and a meaningful error or limitation. The references cover only the scans.
- The Hindi original and duplicate both hash to `99f550c80981edcd063bc82d2a4fcb434e3257a435ed76bdda7ca1115752b74e`. Preserve both aliases. A hash establishes byte identity. Ownership and logical version relationships need explicit metadata.

### Task 2 · Retrieval, answers and graph · pages 3–4

Start with BM25 for word matches, a compact pretrained English sentence encoder for meaning, and reciprocal rank fusion for Hybrid. Fusion can sum `1 / (60 + rank)` over the lists where a passage occurs. Use one-based ranks, stable passage IDs and deterministic tie breaking. This avoids treating cosine and BM25 scores as directly comparable. Persist passage embeddings so the app only encodes the incoming question.

As a sizing example, 180-word windows with 45 words of overlap, stopping at the end of each record, give 7,451 passages. At 384 float32 dimensions the raw vector matrix would take about 10.9 MiB. This excludes model and index overhead. Respect the encoder's token limit, prefer nearby sentence boundaries, and verify coverage from the union of source intervals. Overlap must not inflate the word count.

| Queries | Eligible records before ranking | Test to run |
|---|---:|---|
| Q01–Q03, Q05, Q07, Q08 | 139 | Supreme Court through 31 December 2005 inclusive. Check that a later close match disappears. |
| Q04, Q06, Q10 | 241 | Supreme Court, no date limit. |
| Q09 | 3 | Statutory extracts only. Missing court and date remain eligible because those filters are unset. |

Apply filters before selecting candidates and again to graph additions and answer citations. For Q10, extract the issue from the selected petition's research request in P4 and the disputed certificate in P3. Show the generated question and freeze it across all methods. Keep the private petition out of the shared law index.

Generate a short answer automatically from suitable retrieved sentences, ideally 3–5 when the evidence permits. Cite every assertion and preserve conditions, contrary evidence and uncertainty. For Q10, inspect whether the results cover both a disputed certificate and a voluntary settlement. Decline to conclude when evidence runs out. Never fill an answer from the scoring references.

**Practical graph experiment.** Q01, Q03 and Q09 share a Section 74 theme. Choose 10–15 public records using the permitted reference IDs and your search results. In the supplied text, Saw Pipes (`sc-2438a5933b0f5db1`) mentions Fateh Chand at character 56,492. Fateh Chand (`sc-796c056cd27c4167`) mentions the Act's section at 2,883. The section starts at 11,960 in `statute-contract-extract`, mapped to page 31. These are starting points to inspect, not a recorded traversal.

Save exact source spans for each edge and qualify section nodes by Act. Show a path actually followed, the returned passage and an unsuccessful attempt. For Q09 return only eligible statute evidence. For Q01 and Q03 the statute cannot be returned under the court filter. Compare identical Hybrid runs with links off and on across the three cases. Show at least one answer both ways. Explain any lack of improvement. The graph experiment uses a deliberately selected subset, so avoid broad claims.

### Task 3 · Train a scorer and run a controlled comparison · pages 5–6

**A real leakage risk.** The train judgment `sc-a2ed0c333c005b26` (Kailash Nath Associates) contains consecutive 12-word sequences shared with references for Q01, Q02, Q03 and Q09 after lowercasing and tokenising letters and numbers. Keep it searchable. For simplicity, omit it from your annotation pool. Screen proposed passages for copied evaluation text even when their split is train. A word-sequence match is a review flag, not proof that every paragraph overlaps.

**A manageable annotation plan** uses six distinct train families, two questions per family and five passages per question. This gives 12 questions and 60 unique pairs. Reserve the last two families before fitting, giving 40 fit rows and 20 validation rows across four held-out questions. Keep passages from held-out families out of fit negatives too. Five passages per validation question make reciprocal rank informative even when a top-five recall calculation would retrieve everything.

These six records total 12,123 words. The character locations are reading aids in the original text. Read surrounding paragraphs and check every label yourself.

| Proposed use | Train document ID | Two issues to investigate | Approximate character positions |
|---|---|---|---|
| Fit | `sc-12cb93e0f0bcbd28` · United Bank | How authority to sign was established, how a procedural defect could be cured | 8,081 and 9,723 |
| Fit | `sc-73f8e5040cbd8f39` · Sasankan | Factors affecting discretion over interest, the rate ultimately ordered | 5,581 and 8,314 |
| Fit | `sc-3d1c9536d8a3cea7` · Oriental Insurance | Role of the vessel valuation, handling of amounts already paid | 6,200 and 7,000 |
| Fit | `sc-354d1a8b8e2589ce` · Kotak | When the funds changed ownership, consequences of a later priority claim | 9,900 and 10,700 |
| Validate | `sc-80c1d776f0a6abcd` · RDS Project | Why a load test was proposed, how the expert committee affected review | 9,573 and 10,411 |
| Validate | `sc-1b274f17b9d58518` · Palanichamy | Where to seek more time, why the extension was refused here | 16,540 and 19,976 |

For every question include a direct positive, a misleading same-topic negative and other clearly checked passages. A passage that weakens the client's argument may be a positive. For example, a request for an interest rate can share numbers and vocabulary with the outcome while failing to establish the rate actually ordered. Store row number, question ID, question, originating family, exact passage, document ID, offsets, binary label and reason. Reject duplicates and ambiguous labels.

1. Fit a small regularised logistic scorer using features computable from any question and passage, such as term coverage, phrase overlap and embedding cosine. Use its numeric score for ordering. Link the method used in your report or README.
2. Compare run A with run B changing only the inclusion of cosine as a feature. Hold pairs, preprocessing, split, objective and other settings fixed. Rank each validation question's labelled passages and select by mean reciprocal rank at five. Declare a tie rule beforehand.
3. Record validation scores and preference. Refit both configurations on all the candidate-created train pairs after selection, as directed on page 5. Keep any separate legal dev labels and all public examples out of fitting. Freeze both configurations before public scoring.
4. Save up to 20 Hybrid passages per question, using all if fewer. Pass identical IDs to both rankers with the same filters, graph setting and question. Keep Hybrid's original order as baseline. Never add a missed reference. Display both orders, numeric scores, selected configuration and metrics.

**Scoring contract.** A defensible passage rule is the same document ID and text hash with at least 50% of the reference's character interval covered by a single returned passage. This threshold is a proposal. Declare it before comparing methods. Count each reference once. If reporting document results separately, deduplicate by document ID before taking five.

- Recall@5 divides distinct references found in the first five by the number of known references for that query. Reciprocal rank is one divided by the first matching rank within five, or zero. Average each metric over questions. For Q10, one of two references at rank one and the other absent gives 0.5 recall and 1.0 reciprocal rank.
- Save per-query scores and average both metrics for Hybrid and the two trained configurations over ten cases. Use the same scoring code for Sparse and Dense, and a separate three-case graph comparison. Reordering just five cannot improve Recall@5. A missing top-20 reference cannot be rescued by reranking.
- References are incomplete. Inspect one miss and distinguish an intake failure, a ranking failure and a useful but unlabelled result. Never select the winner using public results.

### Task 4 · Written evidence and meeting intelligence · pages 7–8

**First half.** Extract from the actual selected PDFs. Distinguish a payment verb from an invoice total, balance, due date, the signing of a certificate or commentary about a revision. In particular, the corrected reply mentions both dates in its change note. The operative payment sentence is in R2. Show source-linked status, amount and date side by side, with the speaker or party identified.

| Source | What the source asserts | Payment date | Where to check |
|---|---|---|---|
| A petition | Partial receipt of INR 80,000 | Missing, store null | P2, amount at [335, 387), missing date at [424, 487) |
| A original reply | Full payment of INR 480,000 | 28 March 2026 | R2, payment at [307, 360) in v1 |
| A corrected reply | Full payment of INR 480,000 | 30 March 2026 | R2, same offsets in v2, different text |
| B note and reply | Both state INR 160,000 paid | 7 April 2026 | B2 and B5 in separate files |

These are test expectations, not app constants. The two replies share an ID and even the same payment offsets. A citation without version identity can silently change meaning. If your extractor changes line breaks, locate and verify the quote in your own representation.

For the nine claim cases, let the checker see only the claim, permitted source and relevant provenance. Resolve permissions before exposing any embedded evidence. Predict **supported**, **unsupported** or **needs review** with a reason. Compare against labels afterward. The groups below describe what the tests probe.

| Cases | What must change the decision |
|---|---|
| C01, C02 | The same amount can support a party's account without establishing a court finding. |
| C03, C04, C06 | Keep the 28 March claim fixed and change only the source version. Then check the revised claim against v2. |
| C05, C08 | Missing information and a disputed account cannot establish an affirmative statement or agreement. |
| C07 | Reject out-of-matter evidence without displaying the other client's passage, even in error output. |
| C09 | A real public judgment cannot establish a particular private transfer. |

Three references count as supported party assertions and six as unsupported. For accuracy, divide correct decisions by nine, including undecided cases in the denominator. Report all decision counts, errors or limitations. A checker that rejects everything already gets 6/9, so show supported cases accepted as well.

**Second half.** Fine-tune one compact pretrained contextual encoder, updating pretrained weights or an adapter. Training only a classification head on frozen embeddings would miss this requirement. Load the transcript from each row's `source_file`. Use the supplied boundaries and the schema's exact 12 IDs. A simple input is the previous utterance, speaker, marked target span and nearby following text. Truncate surrounding context before cutting the target. Exclude labels, split, origin and reference outputs from features.

| Split | Meetings | Spans | Use |
|---|---:|---:|---|
| Train | 80 | 3,893 | Fit weights |
| Dev | 10 | 316 | Choose checkpoint and settings |
| Public evaluation | 10 | 337 | Evaluate initial and final predictions on exactly the same spans |

Save an initial snapshot with a seeded 12-way head. Keep architecture, label IDs and context rules fixed. Pool all 337 evaluation spans and average the 12 class F1 scores equally, using zero for undefined F1. Include each class's precision, recall, F1 and reference count for both versions. Train has 727 ACTION_ITEM spans versus 121 LEGAL_REFERENCE spans. A single accuracy number could obscure poor recognition of infrequent roles.

Load the model in the app. Build Client A's minutes from **predictions** and link the displayed fields back to transcript spans. Check the minutes separately from the classifier score.

- M03–M04 distinguish a recommendation from the agreed current reply. Neither verifies payment.
- M05 assigns Meera to collect bank material by 10 April. M07–M08 assign Arjun a balanced research note by 11 April. Avoid duplicating an action when somebody accepts it.
- M09 requests a readable certificate with no owner or deadline. M10–M11 propose a letter and then explicitly withhold permission to send it. Never create an active dispatch task.
- M12 assigns Arjun a table update after bank material arrives. That dependency is not a calendar deadline. Keep later changes and cancellations linked to earlier actions.

### Task 5 · Reliability and measurement · page 9

Treat these as repeatable tests. Save the observed result, relevant code location and a redacted trace for each.

1. Import both Hindi names. Check that a second alias leaves the number of underlying sources unchanged.
2. Start A on v1, save the citation, select v2, reload the comparison and reopen the old citation. Expect the update and a superseded warning on the original. The petition date stays missing.
3. Warm A's invoice and minutes caches. Switch to B and ask about the same invoice, `INV-2026-017`. Verify B's own figures, no A marker `A-CEDAR-741`, no A minutes or transcript, and rejection of an old A citation. Repeat B to A. Check answer history, previews, downloads and evaluation views too.
4. Scope retrieval and every source lookup on the server using the selected matter and trusted ownership metadata. Keep public law shared. Include matter, versions, model, query and filters in any private cache key. Avoid raw private text in diagnostic logs. Validate uploads, limit file size and page work, and resolve IDs through a registry instead of allowing arbitrary paths. The brief permits a local folder switch without login. This does not establish production multi-user security.
5. Simulate an unavailable dense model. Return an explicit limited Sparse result or a clear error with a request ID and failed stage. Never label a fallback as a successful Hybrid run.
6. Pick one change, for example pre-normalising stored document vectors once instead of recomputing their norms at query time. Use identical vectors, questions, filters and scoring, with result caching disabled. Time full Hybrid retrieval on all ten cases against the million-word indexes. State timing boundaries, hardware, warm-up and repeats. Compare actual ranking quality, mean or median latency and peak process RAM in MiB in separate fresh runs. Include GPU memory if used. Display the before/after table. Base the scaling and GPU discussion on the measured bottleneck.

## 4. Prepare for submission and interview as you work

**Record evidence now.** Each handwritten answer needs 2–4 lines, one real function or file and one specific source, row, prediction or log location. Write only the ten numbered responses on page 12. This checklist tells you what to capture, leaving the answers for your actual runs.

| No. | Save this evidence |
|---:|---|
| 1 | Page and source phrase, extracted output, code that detected or prevented a meaning change. |
| 2 | Compared duplicate values, alias decision and an immutable old payment citation. |
| 3 | One query's first document ID under each of the three retrieval methods, reason and both coverage counts. |
| 4 | Traversed graph path, edge citations and three-question averages with graph off and on. |
| 5 | Hard-negative row number, source, reason and public-case exclusion check. |
| 6 | Ablation run IDs, one change, both metrics for each and one document's rank in both runs. Preserve ranks beyond five. |
| 7 | C03/C04 decisions, evidence versions and the stored missing-date value. |
| 8 | Initial versus trained metrics and an example prediction with context, plus one ownership, revision or deadline decision. |
| 9 | Post-update current date, old citation, B's invoice answer and the enforcing function. |
| 10 | One optimisation, measured time or RAM change, repeat count, quality check and decision. |

**Suggested 3 minute 45 second recording**

| Elapsed | Show on screen |
|---|---|
| 0–30 s | Upload, extracted entity, actual source page and duplicate. |
| 30–90 s | Derive the petition question, open a citation, switch to a graph test, show a path, compare Hybrid and reranked results. |
| 90–135 s | Payment disagreement, missing date, v1 to v2, unchanged claim with changed verdict, open old citation. |
| 135–175 s | Predicted roles, initial and final metrics, minutes, unassigned task and rejected proposal. |
| 175–215 s | Repeat invoice question as B, show a controlled failure and benchmark. |
| 215–225 s | State a real limitation or unfinished feature and where to reproduce the checks. |

**Technical report, maximum two pages.** Page one can cover architecture, source identity, split protection, label review and the two training methods. Page two can hold compact result tables, hardware, one failure and a limitation. Put detailed predictions, per-class rows, query results and training logs in the ZIP with clear pointers.

**Final delivery**

- [ ] Code ZIP with report, code, dependencies, 60+ checked pairs, training and evaluation scripts, logs, predictions, both reranker configurations and meeting checkpoint or reproduction steps.
- [ ] README tested from a fresh copy. Include setup, data location, downloads, preparation times, model loading, index creation, run commands, ablation, evaluation, reset, assumptions, reused libraries, AI assistance and unfinished work. Exclude installed environments, credentials and confidential files.
- [ ] Three separate accessible links for the ZIP, 3–4 minute running-app video and one scanned PDF of all ten handwritten answers. Test each in a private browser window.
- [ ] Use the [submission form](https://docs.google.com/forms/d/e/1FAIpQLSfzINWYnWdxJ_SdruZpHmeEdJdGP8km21KB4qbDC38IWuqFzQ/viewform) with the original application name and email, required academic details and declaration. GitHub is optional. Keep confirmation before 11 AM IST on 25 December 2026.

**Interview rehearsal.** Reproduce one result starting from a clean launch. Trace a score from raw input through offsets, retrieval, filtering, reranking and evaluation. Change a date or upload a revised file and show why only the appropriate outputs change. Explain one case where a metric and a human reading disagree. Expect unseen documents or questions and possibly a small live change. Keep the submitted models and settings fixed for review.
