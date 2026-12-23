# Controlled Reranker Candidate-Depth Ablation: `top-24` vs `top-48` (`wholedoc_doc1_6000`, `dev60`)

- **Collection:** `techqa_wholedoc_v3_1024d`
- **Scope:** Same `dev60` (`40` ans, `20` unans), same cached `voyage-4-nano` embeddings, same RRF (`prefetch=24` dense + `24` BM25, `rrf_k=60`), same `V3_RERANK_CRITERIA`, `max_per_doc=1`, `top_k=8`, `max_context_tokens=6000`.
- **Changed parameter:** ONLY reranker candidate depth (`24` -> `48`).
- **Zero:** sufficiency gate changes, query transformation, generation, semantic judging, paid inference, or `held_out` access.

## Preflight Check
- **Probe question:** `TRAIN_Q042` (`47` candidates, `9430` BGE prompt tokens)
- **Provider model:** `gemini-decision-1` (`inputTokenLimit=262144`)
- **Returned keys:** `47/47` (missing: `[]`)
- **Reported `input_tokens`:** `14158` (ratio vs BGE estimate `1.501`)
- **Latency:** `805.38 ms` | **Cost:** `$0.00`

## Headline Metrics (`n=40` answerable in `dev60`)

| Metric | `top-24` (cached) | `top-48` | Delta (`48 - 24`) |
|---|---:|---:|---:|
| `Hit@1` | 0.7250 (29/40) | 0.7000 (28/40) | -0.0250 |
| `Hit@8` | 0.8000 (32/40) | 0.8500 (34/40) | +0.0500 |
| `MRR@8` | 0.7385 | 0.7375 | -0.0010 |
| Packed hit (`<=6000` tok) | 0.8000 (32/40) | 0.8250 (33/40) | +0.0250 |
| Packed answer-section coverage | 0.5750 (23/40) | 0.5500 (22/40) | -0.0250 |
| Mean packed docs / tokens (all 60) | 6.78 / 5094.4 | 7.03 / 5121.8 | +0.25 / +27.4 |

## Recovery of the 3 Candidate-Cutoff Misses

| Question | Gold Doc | RRF-48 Rank | `top-24` Top-8 / Packed | `top-48` Rerank Rank | `top-48` Top-8 Rank | `top-48` Packed? | `top-48` Ans Sec? | `top-48` Score |
|---|---|---:|---|---:|---:|:---:|:---:|---:|
| `DEV_Q149` | `['swg21974106.txt']` | 29 | None / None | 8 | 8 | 8 | False | 0.4073 |
| `TRAIN_Q017` | `['swg27019359.txt']` | 34 | None / None | 1 | 1 | 1 | False | 0.7391 |
| `TRAIN_Q199` | `['swg21397335.txt']` | 27 | None / None | 1 | 1 | 1 | True | 0.6797 |

## Gold-Document Hits Gained & Lost (`Hit@8` / Packed / Answer Section)
- **`Hit@8` gained:** `['DEV_Q149', 'TRAIN_Q017', 'TRAIN_Q199']`
- **`Hit@8` lost:** `['TRAIN_Q042']`
- **Packed hit gained:** `['DEV_Q149', 'TRAIN_Q017', 'TRAIN_Q199']`
- **Packed hit lost:** `['DEV_Q258', 'TRAIN_Q042']`
- **Answer section gained:** `['TRAIN_Q199']`
- **Answer section lost:** `['DEV_Q258', 'TRAIN_Q042']`
- **Rank-changed answerables (unchanged Hit@8 status):** `5`

## Reranker Operations, Latency, Tokens & Errors

| Metric | `top-24` (cached) | `top-48` |
|---|---:|---:|
| Live API calls | 0 | 59 |
| Cache hits | 60 | 1 |
| `429` rate-limit hits | 0 | 0 |
| Errors | 0 | 0 |
| Truncated/missing answer keys | 0 | 0 |
| Input tokens (mean / min / max / total) | 6879.6 / 6222 / 8215 / 412775 | 11515.2 / 8003 / 14806 / 690915 |
| Output tokens (total) | 0 | 0 |
| Latency p50 / p95 / max (ms) | 1197.93 / 1696.64 / 1899.84 | 1336.85 / 2562.89 / 3714.01 |
| Candidate pool size (min / mean / max) | 24 / 24 / 24 | 27 / 40.62 / 48 |

## Exact Per-Question Changes (`dev60`, all rows where top-8 docs, gold rank, packed hit, or ans section changed)

| Question | Label | Gold Doc | `rrf48` Rank | `24->48` Top-8 Rank | `24->48` Packed Rank | `24->48` Ans Sec | `top-24` Hit8 | `top-48` Hit8 | Top-8 Doc Overlap (`|∩|/8`) | `top-48` `in_tok` | `top-48` `lat_ms` |
|---|---|---|---:|---:|---:|---:|:---:|:---:|---:|---:|---:|
| `DEV_Q008` | ans | swg21412061.txt | 2 | 1 -> 1 | 1 -> 1 | True -> True | 1.0 | 1.0 | 6/8 | 11953 | 993.7 |
| `DEV_Q030` | ans | swg21636533.txt | 1 | 1 -> 1 | 1 -> 1 | True -> True | 1.0 | 1.0 | 7/8 | 9178 | 708.1 |
| `DEV_Q067` | ans | swg21615427.txt | — | None -> None | None -> None | False -> False | 0.0 | 0.0 | 6/8 | 13057 | 1839.5 |
| `DEV_Q076` | unans | — | — | None -> None | None -> None | None -> None | None | None | 7/8 | 9408 | 990.9 |
| `DEV_Q088` | ans | swg21320206.txt | 2 | 8 -> 5 | 8 -> 5 | True -> True | 1.0 | 1.0 | 7/8 | 13431 | 941.2 |
| `DEV_Q106` | ans | swg21431301.txt | 1 | 1 -> 1 | 1 -> 1 | True -> True | 1.0 | 1.0 | 5/8 | 11991 | 733.8 |
| `DEV_Q107` | unans | — | — | None -> None | None -> None | None -> None | None | None | 5/8 | 13135 | 894.3 |
| `DEV_Q141` | ans | swg21701910.txt | 11 | 1 -> 1 | 1 -> 1 | True -> True | 1.0 | 1.0 | 6/8 | 10635 | 1038.0 |
| `DEV_Q147` | unans | — | — | None -> None | None -> None | None -> None | None | None | 4/8 | 12063 | 836.5 |
| `DEV_Q149` | ans | swg21974106.txt | 29 | None -> 8 | None -> 8 | False -> False | 0.0 | 1.0 | 5/8 | 10723 | 1068.8 |
| `DEV_Q153` | ans | swg21409481.txt | 1 | 1 -> 1 | 1 -> 1 | True -> True | 1.0 | 1.0 | 5/8 | 10865 | 1147.8 |
| `DEV_Q159` | unans | — | — | None -> None | None -> None | None -> None | None | None | 5/8 | 12071 | 768.1 |
| `DEV_Q178` | unans | — | — | None -> None | None -> None | None -> None | None | None | 4/8 | 13111 | 1336.8 |
| `DEV_Q189` | unans | — | — | None -> None | None -> None | None -> None | None | None | 5/8 | 10175 | 992.6 |
| `DEV_Q209` | ans | swg21696083.txt | 8 | 1 -> 1 | 1 -> 1 | True -> True | 1.0 | 1.0 | 6/8 | 9885 | 1819.5 |
| `DEV_Q258` | ans | swg21653905.txt | 6 | 4 -> 7 | 4 -> None | True -> False | 1.0 | 1.0 | 7/8 | 12312 | 1409.8 |
| `DEV_Q291` | ans | swg21639640.txt | 1 | 1 -> 2 | 1 -> 2 | True -> True | 1.0 | 1.0 | 4/8 | 11109 | 1040.6 |
| `DEV_Q292` | ans | swg21566663.txt | 1 | 1 -> 1 | 1 -> 1 | True -> True | 1.0 | 1.0 | 7/8 | 9346 | 835.9 |
| `DEV_Q293` | unans | — | — | None -> None | None -> None | None -> None | None | None | 7/8 | 11930 | 1001.8 |
| `TRAIN_Q001` | ans | swg21675316.txt | 1 | 1 -> 1 | 1 -> 1 | True -> True | 1.0 | 1.0 | 6/8 | 10783 | 2026.5 |
| `TRAIN_Q002` | unans | — | — | None -> None | None -> None | None -> None | None | None | 5/8 | 11336 | 1337.2 |
| `TRAIN_Q017` | ans | swg27019359.txt | 34 | None -> 1 | None -> 1 | False -> False | 0.0 | 1.0 | 5/8 | 11900 | 2177.7 |
| `TRAIN_Q022` | unans | — | — | None -> None | None -> None | None -> None | None | None | 6/8 | 12060 | 1289.1 |
| `TRAIN_Q033` | ans | swg21591076.txt | — | None -> None | None -> None | False -> False | 0.0 | 0.0 | 6/8 | 8885 | 1392.4 |
| `TRAIN_Q035` | unans | — | — | None -> None | None -> None | None -> None | None | None | 6/8 | 11940 | 1861.5 |
| `TRAIN_Q042` | ans | swg21664629.txt | 1 | 6 -> None | 6 -> None | True -> False | 1.0 | 0.0 | 3/8 | 14158 | 805.4 |
| `TRAIN_Q060` | ans | swg22009818.txt | 1 | 1 -> 1 | 1 -> 1 | True -> True | 1.0 | 1.0 | 4/8 | 9938 | 1201.4 |
| `TRAIN_Q064` | ans | swg27045339.txt | 1 | 1 -> 1 | 1 -> 1 | False -> False | 1.0 | 1.0 | 3/8 | 14806 | 1924.2 |
| `TRAIN_Q068` | ans | swg21406783.txt | 1 | 1 -> 1 | 1 -> 1 | True -> True | 1.0 | 1.0 | 5/8 | 11452 | 883.3 |
| `TRAIN_Q075` | ans | swg24044440.txt | 1 | 1 -> 1 | 1 -> 1 | False -> False | 1.0 | 1.0 | 6/8 | 8003 | 1087.0 |
| `TRAIN_Q076` | ans | swg22014367.txt | 1 | 1 -> 1 | 1 -> 1 | False -> False | 1.0 | 1.0 | 4/8 | 11952 | 1402.9 |
| `TRAIN_Q078` | unans | — | — | None -> None | None -> None | None -> None | None | None | 5/8 | 11241 | 1245.4 |
| `TRAIN_Q121` | ans | swg21514810.txt | — | None -> None | None -> None | False -> False | 0.0 | 0.0 | 5/8 | 11900 | 994.2 |
| `TRAIN_Q126` | ans | swg22003510.txt | 1 | 1 -> 1 | 1 -> 1 | False -> False | 1.0 | 1.0 | 7/8 | 10321 | 1938.0 |
| `TRAIN_Q199` | ans | swg21397335.txt | 27 | None -> 1 | None -> 1 | False -> True | 0.0 | 1.0 | 5/8 | 13110 | 1350.5 |
| `TRAIN_Q205` | ans | swg22004607.txt | 1 | 1 -> 1 | 1 -> 1 | True -> True | 1.0 | 1.0 | 4/8 | 13039 | 1723.5 |
| `TRAIN_Q238` | unans | — | — | None -> None | None -> None | None -> None | None | None | 5/8 | 12505 | 1154.2 |
| `TRAIN_Q249` | unans | — | — | None -> None | None -> None | None -> None | None | None | 4/8 | 9404 | 3714.0 |
| `TRAIN_Q282` | unans | — | — | None -> None | None -> None | None -> None | None | None | 4/8 | 13538 | 3141.0 |
| `TRAIN_Q290` | unans | — | — | None -> None | None -> None | None -> None | None | None | 6/8 | 12392 | 1637.9 |
| `TRAIN_Q302` | ans | swg22013955.txt | 1 | 1 -> 1 | 1 -> 1 | False -> False | 1.0 | 1.0 | 6/8 | 11950 | 1377.5 |
| `TRAIN_Q315` | unans | — | — | None -> None | None -> None | None -> None | None | None | 6/8 | 12032 | 1070.6 |
| `TRAIN_Q328` | ans | swg21449103.txt | 17 | 1 -> 1 | 1 -> 1 | True -> True | 1.0 | 1.0 | 7/8 | 12230 | 3135.6 |
| `TRAIN_Q352` | ans | swg21425772.txt | — | None -> None | None -> None | False -> False | 0.0 | 0.0 | 4/8 | 8959 | 1525.4 |
| `TRAIN_Q357` | ans | swg21406783.txt | 2 | 1 -> 1 | 1 -> 1 | True -> True | 1.0 | 1.0 | 5/8 | 11273 | 1276.0 |
| `TRAIN_Q369` | ans | swg21999724.txt | 2 | 1 -> 1 | 1 -> 1 | False -> False | 1.0 | 1.0 | 5/8 | 13313 | 1376.8 |
| `TRAIN_Q405` | unans | — | — | None -> None | None -> None | None -> None | None | None | 7/8 | 10141 | 2085.7 |
| `TRAIN_Q420` | unans | — | — | None -> None | None -> None | None -> None | None | None | 5/8 | 14416 | 938.9 |
| `TRAIN_Q448` | ans | swg21649798.txt | 3 | 1 -> 1 | 1 -> 1 | True -> True | 1.0 | 1.0 | 7/8 | 9433 | 1584.4 |
| `TRAIN_Q451` | ans | swg21979016.txt | 1 | 1 -> 1 | 1 -> 1 | True -> True | 1.0 | 1.0 | 5/8 | 12418 | 1869.6 |
| `TRAIN_Q452` | ans | swg21680391.txt | 1 | 1 -> 1 | 1 -> 1 | True -> True | 1.0 | 1.0 | 7/8 | 10550 | 1456.7 |
| `TRAIN_Q473` | ans | swg21684365.txt | 24 | 1 -> 5 | 1 -> 5 | True -> True | 1.0 | 1.0 | 5/8 | 11898 | 1497.9 |
| `TRAIN_Q478` | ans | swg21634612.txt | — | None -> None | None -> None | False -> False | 0.0 | 0.0 | 6/8 | 11413 | 1196.2 |
| `TRAIN_Q488` | ans | swg21237078.txt | 1 | 1 -> 1 | 1 -> 1 | True -> True | 1.0 | 1.0 | 4/8 | 10760 | 1629.6 |
| `TRAIN_Q508` | unans | — | — | None -> None | None -> None | None -> None | None | None | 1/8 | 11579 | 1560.3 |
| `TRAIN_Q538` | ans | swg21653030.txt | 1 | 1 -> 1 | 1 -> 1 | False -> False | 1.0 | 1.0 | 3/8 | 12361 | 1584.5 |
| `TRAIN_Q551` | unans | — | — | None -> None | None -> None | None -> None | None | None | 5/8 | 12261 | 1220.2 |
| `TRAIN_Q554` | ans | swg21438047.txt | 3 | 1 -> 3 | 1 -> 3 | True -> True | 1.0 | 1.0 | 7/8 | 11113 | 2562.9 |
| `TRAIN_Q562` | ans | swg27019359.txt | 23 | 1 -> 1 | 1 -> 1 | False -> False | 1.0 | 1.0 | 6/8 | 10699 | 1469.0 |
| `TRAIN_Q576` | ans | swg27021012.txt | 3 | 1 -> 1 | 1 -> 1 | False -> False | 1.0 | 1.0 | 6/8 | 11075 | 1302.2 |
