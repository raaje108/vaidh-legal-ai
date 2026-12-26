# Vaidh | Interview practice and evidence notebook

Start in the project directory. The app and training code are separate so a reviewer can inspect the saved results immediately. Run the following in two PowerShell windows if you want the UI and console together.

```powershell
.local\Scripts\python.exe -m streamlit run app.py --server.port 8518
```

```powershell
.local\Scripts\python.exe replay.py Q01
.local\Scripts\python.exe replay.py Q10
.local\Scripts\python.exe -m unittest -v test_vaidh
```

Read the [assignment](Applied_AI_Student_Pack/Applied_AI_Student_Pack/Applied_AI_Assignment.pdf), open the app, and follow the code while explaining it aloud. Codex generated and tested the implementation, proposed the labels and assisted with the report. Review all 60 [labelled pairs](pairs.jsonl) in their [source context](Applied_AI_Student_Pack/Applied_AI_Student_Pack/data/clean_corpus/documents.jsonl) before relying on them. Explain the help you used accurately.

## The five ideas to be able to explain

### 1. How does an amount stay tied to its source?

Open [documents.py](documents.py). The registry identifies who owns each document, which version it is, its byte hash and the physical PDF page. PDFium extracts selectable text. Tesseract reads a rendered page when the native representation is empty or known to be unreliable. Treat the native and OCR outputs as different representations. Keep raw offsets in the chosen representation. Normalisation expands ligatures and collapses whitespace for comparisons, so indexes into normalised strings are unsafe for opening raw documents.

Try the payment amount in each account. The invoice total appears before the payment but is rejected by the payment-verb pattern. A later sentence that corrects a date is distinct from the sentence asserting payment. The actual comparison values come from payment(), never from review_example.json. Each date remains the relevant party's assertion. A missing date stays Python None, which serialises as JSON null.

**Live exercise.** In a small temporary text string, change the paid amount, leave the total unchanged and call payment(). The test named test_dynamic does this. Explain why the values change without modifying any model.

### 2. Why three search paths?

Open [indexer.py](indexer.py), [research.py](research.py) and [encoder.py](encoder.py). A legal judgment can be extremely long. Splitting lets the reviewer find a precise supporting paragraph. Forty words of nominal overlap reduce boundary loss. The tokenizer can shorten a chunk to protect the encoder's limit. coverage() checks gaps in source coordinates. Adding up all chunk lengths would double-count overlapping words.

BM25 rewards informative terms and limits how much repeating a term helps. Its word frequency is adjusted for passage length. MiniLM instead represents a passage as the masked mean of contextual token vectors. L2-normalising a vector makes its dot product with another unit vector equal their cosine. The embedding model stays frozen.

Reciprocal rank fusion uses 1 / (60 + rank) from each list where a passage appears. A passage at ranks 1 and 4 has fused score 1/61 + 1/64. A passage seen only at rank 1 gets 1/61. This makes a combination meaningful even though BM25 and cosine scores have different units.

The graph is a small collection of dictionaries with explicit endpoints and evidence offsets. The application checks metadata before returning a connected passage. Traversal may go backwards along a mention to find a related judgment. This does not reverse the original citation. A higher-ranked graph neighbour can displace the checked reference. That is what went wrong on Q01.

**Live exercise.** Choose Q09. Confirm that three statutes remain eligible and the first answer opens page 31 of the Act. Switch to Q01. Explain why a statute with a missing court must now be excluded. Open the returned passages and check whether they represent an advocate's argument, quoted precedent or the judgment's own reasoning.

### 3. What actually learned in the reranker?

Open [annotations.py](annotations.py) and [ranking.py](ranking.py). The score is sigmoid(bias + weighted sum of features). Label 1 means a passage answers the question. Evidence against a client is still useful. A hard negative shares words but misses the issue. The loss is regularised binary log loss. A classifier works as a reranker because it produces continuous scores which sort the same candidate list.

A and B share data, splits, feature scaling and optimiser settings. B adds embedding cosine. The mean and standard deviation used by the feature scaler are folded into the saved weights, so loading the JSON is sufficient. Neither row number nor rationale is a feature.

The first 40 pairs determine trial weights. The remaining 20 pairs come from two unseen families. Validation uses four groups of five. Retrieving all five would give every method perfect recall there, so reciprocal rank is the useful choice. T09 places the first relevant result second in the lexical run. The other three first hits are rank 1. Their average is (0.5 + 1 + 1 + 1) / 4 = 0.875.

After selection both configurations are fit again on 60 examples from the legal train split. Public scores are evidence of generalisation, never selection criteria. Only four validation questions and ten public tests are available, so avoid strong statistical claims. The two Maula Bux document IDs can refer to the same dispute without both matching the reference version.

**Live exercise.** In replay.py Q02, locate the same judgment in both lists. In Q10, two references matter. One first-place hit would give reciprocal rank 1 and recall 0.5. If neither reference is in the top 20, the reranker cannot rescue it.

### 4. What does contextual fine-tuning change?

Read [meeting.py](meeting.py). Classification is per supplied span. The input has the target between special tokens and a second segment of context on both sides. Pretrained query, key and value matrices are packed into PyTorch's self-attention layer. Within each head, queries choose how strongly to weight surrounding value vectors through scaled query-key similarities. The mean of target outputs represents the span in context. A linear head supplies 12 logits. The largest chooses one label.

The baseline is a pretrained encoder with an untrained classification head. It has no learned mapping to these 12 roles. Training updates the encoder at 0.0001 and head at 0.001 with AdamW. Less frequent roles receive more weight through the inverse square root of class counts. The chosen model comes from epoch 5, when dev macro-F1 reached 0.8008. Even though training loss continued to fall, dev quality did not consistently improve.

Macro-F1 averages the 12 separate class F1 values. Each class F1 is 2TP / (2TP + FP + FN), with zero assigned when undefined. There are 337 public spans, not ten equally weighted meeting scores. Public macro-F1 rose from 0.0521 to 0.7530. The weak FACT and DOCUMENT_STATUS classes deserve error review. The action-item F1 of 0.849 does not measure correct owners or due dates.

[review.py](review.py) applies separate minutes rules. Review those rules as assumptions. A date next to a statement about past payment should not be promoted into a deadline. M09 is an unassigned request. M10 suggests sending a letter and M11 declines. The resulting checklist must contain no pending instruction to send one. Missing owners and deadlines do not default to the speaker or meeting date.

**Live exercise.** Open the meeting and compare raw S009 with the minutes. The raw model predicts DEADLINE. The downstream rule can display it as a past statement without altering the original score. For claims, explain why a court finding cannot be inferred from an accurate quote of a party.

### 5. Which failure does each safeguard prevent?

A SHA-256 hash establishes identical bytes. It cannot authorise a user. A document ID groups revisions, and the version and offsets recover the exact quote. The client selector changes the active local scope. The server checks that scope before opening a private page. The shared cache holds public search resources only. The scope switch clears result history, uploads, prior citations and model predictions. The private meeting is in the evaluation split for scoring, which grants no additional access.

The performance experiment changes only the timing of document normalisation. Measuring the same ordered requests in separate processes reduces interference from a prior peak memory reading. This is a small local benchmark. Variation in CPU load can move the times. Both rank digests match across all measured queries. No claim of production speed follows from one laptop.

**Live exercise.** Turn on Simulate outage. Point out the stage, request ID and word-only fallback. A real missing model at startup follows the setup error path. Explain why those two failures should be diagnosed separately.

## Page 12 evidence map

Make your own ten numbered handwritten responses after reproducing these checks. Each response needs 2–4 lines naming a code location and one specific artifact. This is a lookup sheet for practice.

| No. | Code to open | Recorded evidence to inspect |
|---|---|---|
| 1 | documents.extract and normalized | [English page 1](runs/controlled-ocr-en_v1.json) preserves “The invoice has NOT been fully paid.” [OCR results](runs/ocr.json) show 0/318 normalised edits and Hindi 1/307. |
| 2 | documents.upload, original and app.show_pdf | [Both hashes](runs/ocr.json) are 99f550c80981edcd063bc82d2a4fcb434e3257a435ed76bdda7ca1115752b74e. PDFium's v1 payment citation is matter-a-response@v1, physical page 1, [308,361). The pack reference uses different ligature offsets. |
| 3 | research.Library.search | [Q01](runs/search.json) first IDs in Sparse, Dense and Hybrid are sc-2438a5933b0f5db1, sc-26aa2adfaf277f30 and sc-2438a5933b0f5db1. Compare literal section terms against semantic similarity. [Coverage](runs/coverage.json) is 244 records, 1,000,000 words and 7,807 passages per index. |
| 4 | research.graph and expand | [Graph](runs/graph.json) includes Saw Pipes at offset 56,492 mentioning Fateh Chand. Q01 also traverses Saw Pipes through Section 74 to sc-7e4e483983b04ca5. [Three-case averages](runs/search.json) show recall 0.8333 to 0.5000 and MRR 0.5833 to 0.4444. |
| 5 | ranking.validate | [Row 11](pairs.jsonl), T03, sc-73f8e5040cbd8f39 [2232,2742), gives earlier tribunal rates. Compare the final court direction in row 15. The guard rejects non-train cases and shared 12-token reference sequences. |
| 6 | ranking.features and fit | [Frozen runs](runs/rankers.json) and [public orders](runs/search.json). Lexical recall 0.70 and MRR 0.4733. Adding cosine gives 0.75 and 0.5700. On Q02 the first appearance of sc-2438a5933b0f5db1 moves from rank 1 to rank 3. |
| 7 | review.judge and documents.payment | [C03 and C04](runs/claims.json) show supported, then unsupported. The petition's missing date is None. Both examples keep the same claim. |
| 8 | meeting.Roles.forward, train and review.minutes | [Per-role results](runs/meeting_scores.json) and [predictions](runs/predictions.jsonl), especially S009. Contrast M10's proposal and M11's decision. M09 has no assigned owner or deadline. |
| 9 | core.authorize, documents.resolve, invoice and app.clear | [Original](runs/matter-a-response_v1.json) states 28 March 2026. [Current](runs/matter-a-response_v2.json) states 30 March. [B's reply](runs/matter-b-response_v1.json) states INR 160,000 on 7 April 2026. |
| 10 | research.Library.search and evaluate.measure | [Before](runs/before.json) and [after](runs/after.json). Median 17.78 to 7.88 ms, three repeats of ten after a warm pass. Mean recall 0.65 in both and identical ordered top-20 digests. |

**Before submitting** review the AI disclosure, independently verify the pairs and linked outputs, test the three share links in a private browser window, use the application name and email, complete the academic details and keep the form confirmation. The deadline in the pack is 25 December 2026 at 11 AM IST.
