![Vaidh · Legal research and evidence review](project-cover.svg)

# Vaidh · Legal research and evidence review

Two companies disagree about the same invoice. Vaidh lets a reviewer open each source sentence, compare corrected documents and search related judgments locally.

[Technical report](https://github.com/raaje108/vaidh-legal-ai/blob/main/output/pdf/Technical_Report.pdf) · [Search evaluation](runs/search.json) · [Meeting model](meeting.py) · [Setup](#start-a-fresh-copy)

![Comparing the two synthetic accounts in Vaidh](review-preview.png)

**Retrieval benchmark** · Precomputing vector normalisation reduced median search latency from 17.78 to 7.88 ms on 30 timed CPU searches per configuration. The top 20 rankings stayed identical.

## Start a fresh copy

Test platform: Windows x64, CPython 3.13.5, Intel family 6 model 154, CPU only. Use a short local folder such as C:/Vaidh. Allow several GB of disk space for the environment and pip cache. No account, system Tesseract, GPU, paid API or separate graph service is needed.

1. Extract the code ZIP. Open PowerShell in the folder containing app.py.
2. Locate the original student pack directory containing Applied_AI_Assignment.pdf, file_manifest.json and data/. Set VAIDH_PACK to that directory. The default is the double nested Applied_AI_Student_Pack/Applied_AI_Student_Pack under this folder. Keep the original data unchanged. The submission ZIP omits the supplied pack.
3. Run the following. Replace the example data path with your own if it differs.

```powershell
$env:VAIDH_PACK = "C:\data\Applied_AI_Student_Pack"
py -3.13 -m venv .local
.local\Scripts\python.exe -m pip install --only-binary=:all: -r requirements-lock.txt
.local\Scripts\python.exe -m pip check
.local\Scripts\python.exe core.py
.local\Scripts\python.exe fetch.py
.local\Scripts\python.exe -m unittest -v test_vaidh
.local\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8518
```

Visit [the local app](http://127.0.0.1:8518). Use Ctrl+C to stop. Reset demo clears this session's uploaded documents, aliases, saved citations, predicted minutes and current selection state. Select A if necessary. The current reply starts at v1. The prepared development folder already has assets and environments. In that folder [start.cmd](start.cmd) is sufficient. In a fresh shell, repeat the pack environment variable if the data is elsewhere.

Initial setup uses HTTPS to obtain PyPI wheels and about 114 MB of model, vocabulary and OCR data. Download time depends on connectivity. The Windows lock is the tested environment. requirements.txt gives direct dependencies only. fetch.py checks SHA-256 values against assets.lock.json, uses pinned upstream revisions and downloads no executable model code. Keep assets/, runs/ and the original pack available. With those in place there are no downloads at runtime. Cold model loading takes longer than a warm query. Index construction took about 590 s and nine fine-tuning epochs took 230 s on this machine, partly concurrently. These do not run on startup.

## Try the workflow

1. In **Client review**, click either amount and inspect the supporting sentence. Save the original reply payment citation, change to Corrected, then reopen the saved citation. A superseded warning accompanies the old page. The petition's missing date remains null. Inspect C03 and C04, then Meeting minutes and the predicted roles. The documents and the minutes are in the same matter view.
2. In **Sources**, compare the page image and linked entities. Import the supplied Hindi duplicate to see the alias check. Additional uploads accept one selected page per import, up to 16 MiB and 500 pages, session only. The four supplied public PDFs use their assigned page. English and Hindi OCR are supported. Use the two document selectors in Client review to compare a new account or reply. The fixed v1/v2 control applies to the supplied reply.
3. In **Research**, type a question or choose Client A petition. The latter derives a question from the selected text without copying the evaluation prompt. Search with links off first. Compare Sparse, Dense, Hybrid and the two rerankings. Hybrid + reranker corresponds to the validation choice. Turn on Follow source links, select Q09 and search again. Open link evidence and the retrieved page. A judgment opens its text because court PDFs were not supplied. Q01 and Q10 are the other graph checks. An uploaded petition can also supply a question.
4. In **Evaluation**, inspect saved rankings, three graph comparisons, ten-query means, both training runs, per-role metrics and timing. The full Q10 and claim traces are limited to A. To demonstrate failure select Simulate outage and search Q01. The intentionally simulated encoder error returns words only and a request ID. A startup failure such as absent model files has a separate setup error.
5. Switch to B and review the default invoice question. Only B's note and reply appear. Try switching back to A. For this local assignment the folder selector changes the server-side scope. It is not multi-user authentication.

## Reproduce all runs

For a quick live check, run `.local\Scripts\python.exe replay.py Q01`. It recomputes all five orders from the models, compares them with the saved results, follows graph links and prints evidence checks. Q01 through Q10 are supported.

Use a separate copy to preserve the recorded run. Run in order from the project root with the same pack and assets. The programs overwrite their respective outputs. Do not train on the extra interview questions.

```powershell
.local\Scripts\python.exe core.py
.local\Scripts\python.exe fetch.py
.local\Scripts\python.exe documents.py
.local\Scripts\python.exe annotations.py
.local\Scripts\python.exe ranking.py
.local\Scripts\python.exe meeting.py
.local\Scripts\python.exe indexer.py
.local\Scripts\python.exe review.py
.local\Scripts\python.exe evaluate.py
.local\Scripts\python.exe -m unittest -v test_vaidh
.local\Scripts\python.exe report.py
```

The report script writes output/pdf/Technical_Report.pdf. Its discussion describes the recorded run. Review the prose after any new experiment. Seed 42 fixes the initial head and training order. Runtime, peak working set and floating point results can vary. Running only the app never refits a model.

| File | What to inspect |
|---|---|
| core.py, documents.py | Registry scope, source hashes, physical pages, offsets, NFKC matching, CER, payment and petition extraction |
| encoder.py, indexer.py | Explicit BERT attention weight mapping, token-limited passages, mean pooling, full coverage and unnormalised NumPy vectors |
| research.py | BM25 with k1 1.5 and b 0.75, cosine, reciprocal rank fusion, 12 evidence-backed edges over 10 records, sentence selection |
| annotations.py, pairs.jsonl | Source reading notes, label reasons and 60 exact checked pairs, two questions per family |
| ranking.py, runs/rankers.json | Overlap guard, learned coefficients, labels by question, validation order and predeclared tie rule |
| meeting.py, review.py | Context construction, weighted fine-tuning, classifier, minutes and claim policy |
| runs/training.json, predictions.jsonl and meeting_scores.json under runs/ | Loss, dev history, public predictions and per-class metrics. initial.safetensors and roles.safetensors store the two snapshots |
| evaluate.py, runs/search.json | Each query, filters, identical pools, both numeric score maps, rank orders, graph paths, answers, scores and means |
| runs/parts.jsonl, dense.npy, coverage.json under runs/ | Passage IDs are zero-based row indices. A quoted interval is [start,end) in exact source text |
| runs/ocr.json, claims.json, graph.json, before.json and after.json under runs/ | Raw errors, decision reasons, edge evidence and timing series |

## Experiment rules and limitations

- Search covers all 244 documents. Training uses only train judgments. Each passage is at most 180 words with a nominal 40-word overlap, shortened for sentence boundaries or 254 WordPieces. The same passage rows feed both indexes. Each candidate carries the document ID and text hash. A court or date filter excludes unknown metadata when that restriction applies. A null filter imposes no restriction. The six dated queries have 139 eligible records. For example, the January 2015 Kailash Nath decision is outside Q01's 2005 cutoff. Q09 allows the three statutes with unknown court/date.
- Passage metrics count each anchor once with at least half the reference characters covered in one same-version passage. Per-query recall and first-hit reciprocal rank are averaged separately. The ten queries contain 11 known anchors. Other useful text is unlabelled. Q10 explicitly seeks limiting evidence as well as supporting evidence. Extractive answers preserve quotes. Similarity and keyword thresholds can still yield an irrelevant sentence or miss needed context. They do not verify current law.
- The graph uses named identities and exact source evidence from the pack. Each mention can be traversed in either direction. Section 74 is qualified by the Contract Act. Two Maula Bux records are left distinct. Only permitted neighbours can contribute passages. An additive bonus promotes linked candidates. It can overvalue mentions, as in Q01. Graph stays off in the frozen reranking comparison.
- Reading notes in annotations.py define the exact selection and a reason for each label. Contrasting passages were checked in source context for subject, speaker and procedural stage. Each question has one positive and four negatives, including plausible distractors from the same case. T01–T08 use four fit families. T09–T12 use two held-out families. No legal dev labels were added. Overlapping 12-token evaluation quotes are rejected. This heuristic cannot catch every paraphrase.
- The [logistic regression method](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html) uses standardised term coverage, set cosine and bigram overlap. Only run B adds the pretrained semantic cosine. Both use balanced labels and C=0.5. The saved weights already incorporate scaling. Both achieved 0.875 validation MRR@5. Lexical wins ties by design. Both refit on all 60 train-derived pairs before the public run. A numeric sigmoid score orders the common Hybrid pool. No candidate was injected from references.
- The contextual role encoder sees the target span, the 13 preceding and 13 following WordPieces from its transcript, with separate segment IDs. A 12-way head reads the mean of target hidden states. Both encoder and head update with AdamW. Class weights are inverse square roots of training frequencies. All 337 evaluation spans are pooled, undefined F1 is zero and all 12 classes have equal weight. Only dev chooses the epoch. Repeated synthetic wording limits generalisation. Minutes apply explicit downstream rules for commitments, revisions, dates and unknowns. The raw classifier labels remain visible. Complex co-reference and date changes require human checking.
- All nine supplied claims run through a narrow rule checker before expected labels are read. An unresolved or uncertain claim counts as undecided and never earns an accuracy point. Reference values never populate the comparison. No account proves a bank transfer. Monetary rules are designed for the English INR sentences in this pack. New layouts, multi-event paragraphs, decimal or ambiguous dates and unusual names may require manual review.
- Timing excludes startup, UI rendering and answers. Before and after are fresh processes timing top-20 Hybrid retrieval, ten cases, one warm pass and three measured passes, no result cache. Pre-normalisation reduces repeated memory traffic. Index building was the largest observed offline cost. A GPU could accelerate encoding. For much larger online workloads, measure approximate nearest-neighbour search against exact recall before adopting it.

## Security, reuse and disclosure

Local academic prototype for synthetic evidence. Do not expose it on the network or process confidential or potentially hostile files. The code checks ownership before file access, ignores upload names as filesystem paths, bounds PDF size and rendering, and clears private session data when switching matters. Read-only public indexes are shared. Upload handling uses PDFium and Tesseract in-process. There is no hostile-file sandbox, strong user authentication, encrypted artifact store or guaranteed deletion of OS caches. Users with filesystem access can read all supplied assessment artifacts. Only trusted locally generated files should be used for models and runs. Test cases cover wrong-client citations, filenames, forged claim values, updates, stale versions and failures.

The student pack remains the original publishers' material. This project reuses [MiniLM](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2), [Google BERT Tiny](https://huggingface.co/google/bert_uncased_L-2_H-128_A-2) and [Tesseract language data](https://github.com/tesseract-ocr/tessdata_fast) with the libraries in requirements.txt. The pinned weights are downloaded separately. The code uses PyTorch, a WordPiece tokenizer and safetensors, with explicit attention projection mapping. No remote model scripts execute.

AI disclosure: OpenAI Codex generated substantial implementation code, proposed and checked relevance examples against the supplied text, ran training and evaluation, tested the app, and assisted with the report and captioned browser demo. The candidate must independently review the labels, assumptions, results and implementation and disclose assistance accurately. Handwritten responses and the submission declaration are personal steps.

---

[More projects by Keshav Bhardwaj](https://raaje108.github.io/raaje108/)
