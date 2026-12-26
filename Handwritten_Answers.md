# Vaidh | Ten handwritten answer drafts

Use the four short lines under each question as a draft. Check the evidence, then write in your own words. The interview notes are for practice only. Submit one scan of your numbered handwritten answers.

## 1. Which OCR check preserved the meaning?

On controlled_ocr_en_scan.pdf, p. 1, the source and OCR both read  
“The invoice has NOT been fully paid.” Native extraction was empty.  
documents.py process() forced OCR, preserving “NOT” in  
runs/controlled-ocr-en_v1.json. The normalised CER was 0/318.

**Interview question — Could a low error rate still hide a serious mistake?**

Yes. Losing one negation could reverse the payment claim. The scan had empty native text. process() explicitly sends controlled scans to Tesseract through extract(), which also falls back to OCR for very short or corrupt text. CER compares normalised text with the reference. I would also check the negation and both amounts against the page.

## 2. How did the app detect the duplicate and preserve the old link?

In runs/ocr.json, both Hindi files had the same SHA-256 value  
99f550c80981edcd063bc82d2a4fcb434e3257a435ed76bdda7ca1115752b74e.  
documents.py upload() reused the source. The UI kept an alias.  
matter-a-response@v1, p. 1, [308,361) still opens the original sentence.

**Interview question — Why keep a version ID as well as a file hash?**

The hash identifies identical bytes. The version identifies which wording the citation supports. Both replies place the payment sentence at the same offsets in our PDFium text. The half-open interval includes character 308 through 360. app.py show_pdf() opens the saved version and warns when a newer reply is current. The supplied reference uses different offsets because its extractor kept a ligature.

## 3. Why did the search methods rank different documents first?

Q01 in runs/search.json put sc-2438a5933b0f5db1 first for Sparse and Hybrid.  
Dense put sc-26aa2adfaf277f30 first. In research.py, Library.search()  
fused ranks 1 and 2 for passage 1698, so it won Hybrid.  
Both indexes covered 244 records and 1,000,000 words (runs/coverage.json).

**Interview question — Why combine ranks instead of averaging the two scores?**

BM25 rewards informative word matches. Dense search uses cosine similarity between MiniLM vectors. Their scales differ. Reciprocal rank fusion gives passage 1698 a score of 1/61 + 1/62, about 0.0325. It ranks first in Sparse and second in Dense. Fusion operates on passage IDs, so two different passages from one document do not automatically reinforce each other.

## 4. What did the graph retrieve, and did it help?

For Q01, research.py expand() followed sc-2438a5933b0f5db1  
to sc-796c056cd27c4167 (runs/graph.json, offset 56492).  
Across Q01, Q09 and Q10, enabling links cut mean Recall@5 from 0.8333  
to 0.5000 and MRR@5 from 0.5833 to 0.4444. Q01’s hit fell from 4th to 9th.

**Interview question — How could the graph find the right case and still hurt recall?**

Saw Pipes mentions Fateh Chand. The link promoted passage 3860 from that judgment. The checked passage was 3857. It dropped below the top five because the boost rewarded mentions. Q09 stayed first. Q10’s first hit fell from second to third. The comparison in runs/search.json uses the same three queries and filters. A citation alone cannot establish agreement or relevance.

## 5. Which hard negative did you use, and how did you prevent leakage?

pairs.jsonl row 11, T03, uses sc-73f8e5040cbd8f39 [2232,2742).  
It shares interest-rate terms but gives the tribunal’s earlier rates,  
so its label is 0. Row 15 gives the final 9% order.  
ranking.py validate() rejects non-train cases and copied reference text.

**Interview question — Why is this more useful than a random irrelevant paragraph?**

Row 11 discusses the same dispute and mentions 25% and 19.4%. A keyword matcher could easily prefer it. The question asks what the Supreme Court finally directed. That distinction makes this a hard negative. The code checks the split, family, public questions and shared sequences of 12 tokens. This catches literal reuse but can miss paraphrases.

## 6. What changed between the two reranker runs?

ranking.py features() added only embedding cosine to Lexical.  
In runs/search.json, Lexical scored 0.7000 Recall@5 and 0.4733 MRR@5.  
Lexical + cosine scored 0.7500 and 0.5700, respectively.  
For Q02, sc-2438a5933b0f5db1 first appeared at rank 1 versus rank 3.

**Interview question — Why keep Lexical when cosine did better publicly?**

Both runs scored 0.875 validation MRR@5 on four questions from two held-out families. The simpler model won the tie before public evaluation. Both were refit on all 60 training pairs, frozen and given identical Hybrid pools. For Q02, passage 1722 itself moved from first to third. Selecting by public scores would use the test set for tuning.

## 7. What happened when only the citation changed?

review.py judge() checked the same INR 480,000 claim dated 28 March 2026.  
In runs/claims.json, C03 was supported by v1. C04 was unsupported  
because v2 says 30 March. documents.py payment() stores the  
petition’s missing receipt date as Python None, or null in JSON.

**Interview question — Does C03 prove the payment occurred?**

No. The claim is about what the reply says. The amount and date agree with v1. Only the citation changes in C04, so that date mismatch explains the reversal. C06 uses the corrected 30 March claim and is supported. An invoice date, a due date or another party’s assertion cannot fill the petition’s missing receipt date.

## 8. What changed after meeting fine-tuning?

meeting.py train() raised macro-F1 from 0.0521 to 0.7530 on 337 spans  
(runs/meeting_scores.json). M10 proposes sending a letter.  
M11 rejects sending it, so review.py minutes() leaves it inactive.  
M09’s certificate request stays open with no owner or deadline.

**Interview question — How do you separate a prediction from a minutes rule?**

The same 12-label head and context format were evaluated before and after updating BERT and the head. Epoch 5 won on dev. In runs/predictions.jsonl, S036 is a recommendation and S040 is a decision. The minutes code links the later rejection to the earlier proposal. The raw model also mislabelled S009, a historical date, as a deadline. A downstream rule corrects the display without changing the reported score.

## 9. What did the correction and client switch show?

A’s current v2 states 30 March 2026. The saved matter-a-response@v1  
citation, p. 1 [308,361), still states 28 March 2026.  
B’s INV-2026-017 shows INR 160,000 paid on 7 April 2026 (B2 and B5).  
core.py authorize() checks ownership and app.py clear() clears private state.

**Interview question — Why is filtering the invoice number insufficient?**

Both matters use the same invoice ID. documents.py invoice() restricts files by matter and resolve() checks ownership before opening a source. The client switch clears saved citations, minutes, uploads and previous results. B’s note and reply agree on the payment. The note separately reports INR 320,000 outstanding. This is local folder separation, not production authentication.

## 10. Which optimisation was worth keeping?

research.py Library pre-normalised document vectors once.  
In runs/before.json and runs/after.json, median Hybrid latency fell  
from 17.78 to 7.88 ms over 10 queries × 3 timed passes per setup.  
I kept it because the top 20 stayed identical and Recall@5 stayed 0.65.

**Interview question — How was the timing comparison kept fair?**

evaluate.py measure() used a separate process for each configuration, one warm-up pass, then 30 timed searches per configuration. The same CPU, questions, filters and full corpus were used without caching answers. Document vectors do not change between searches. Normalising them once avoids repeated work. The median fell about 55.7%. The timing covers retrieval only, excluding startup, UI and answer generation.
