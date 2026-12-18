# Results

100 questions, 57 topics. Config picked on dev: **paragraph-800/dense+rerank**

## All questions

| config | recall@1 | recall@5 | recall@10 | recall@budget | mrr | ndcg@10 |
|---|---|---|---|---|---|---|
| fixed-400/bm25 | 0.43 | 0.62 | 0.68 | 0.68 | 0.51 | 0.54 |
| fixed-400/bm25+rerank | 0.43 | 0.63 | 0.70 | 0.70 | 0.52 | 0.56 |
| fixed-400/dense | 0.45 | 0.62 | 0.71 | 0.71 | 0.53 | 0.57 |
| fixed-400/dense+rerank | 0.46 | 0.65 | 0.73 | 0.73 | 0.55 | 0.59 |
| fixed-400/hybrid | 0.47 | 0.60 | 0.77 | 0.77 | 0.55 | 0.59 |
| fixed-400/hybrid+rerank | 0.49 | 0.66 | 0.77 | 0.77 | 0.57 | 0.61 |
| fixed-800/bm25 | 0.55 | 0.68 | 0.73 | 0.68 | 0.60 | 0.63 |
| fixed-800/bm25+rerank | 0.53 | 0.70 | 0.72 | 0.70 | 0.59 | 0.62 |
| fixed-800/dense | 0.55 | 0.72 | 0.77 | 0.72 | 0.61 | 0.64 |
| fixed-800/dense+rerank | 0.60 | 0.73 | 0.79 | 0.73 | 0.65 | 0.68 |
| fixed-800/hybrid | 0.55 | 0.70 | 0.78 | 0.70 | 0.61 | 0.64 |
| fixed-800/hybrid+rerank | 0.55 | 0.70 | 0.78 | 0.70 | 0.62 | 0.65 |
| fixed-1600/bm25 | 0.52 | 0.67 | 0.76 | 0.59 | 0.59 | 0.63 |
| fixed-1600/bm25+rerank | 0.51 | 0.69 | 0.76 | 0.62 | 0.59 | 0.63 |
| fixed-1600/dense | 0.55 | 0.74 | 0.80 | 0.64 | 0.63 | 0.66 |
| fixed-1600/dense+rerank | 0.60 | 0.73 | 0.79 | 0.67 | 0.66 | 0.69 |
| fixed-1600/hybrid | 0.57 | 0.69 | 0.77 | 0.62 | 0.62 | 0.66 |
| fixed-1600/hybrid+rerank | 0.57 | 0.71 | 0.79 | 0.64 | 0.63 | 0.67 |
| paragraph-800/bm25 | 0.52 | 0.69 | 0.75 | 0.69 | 0.59 | 0.63 |
| paragraph-800/bm25+rerank | 0.51 | 0.70 | 0.76 | 0.70 | 0.59 | 0.63 |
| paragraph-800/dense | 0.51 | 0.71 | 0.82 | 0.73 | 0.60 | 0.65 |
| paragraph-800/dense+rerank | 0.57 | 0.72 | 0.84 | 0.75 | 0.64 | 0.69 |
| paragraph-800/hybrid | 0.54 | 0.72 | 0.79 | 0.73 | 0.61 | 0.65 |
| paragraph-800/hybrid+rerank | 0.54 | 0.71 | 0.79 | 0.74 | 0.61 | 0.65 |

## Picked config by split and category

| config | recall@1 | recall@5 | recall@10 | recall@budget | mrr | ndcg@10 |
|---|---|---|---|---|---|---|
| dev | 0.58 | 0.76 | 0.84 | 0.80 | 0.66 | 0.70 |
| test | 0.56 | 0.68 | 0.84 | 0.70 | 0.62 | 0.67 |
| keyword | 0.90 | 1.00 | 1.00 | 1.00 | 0.93 | 0.95 |
| scenario | 0.49 | 0.74 | 0.92 | 0.77 | 0.61 | 0.68 |
| paraphrase | 0.10 | 0.14 | 0.38 | 0.24 | 0.14 | 0.19 |

## One change at a time from the picked config, all questions

Difference = variant minus picked, with a 95% bootstrap interval.

| variant | recall@10 | recall@budget | mrr |
|---|---|---|---|
| fixed-400/dense+rerank | -0.11 [-0.18, -0.05] | -0.02 [-0.09, +0.05] | -0.09 [-0.15, -0.03] |
| fixed-800/dense+rerank | -0.05 [-0.10, -0.01] | -0.02 [-0.08, +0.04] | +0.02 [-0.02, +0.06] |
| fixed-1600/dense+rerank | -0.05 [-0.10, +0.00] | -0.08 [-0.15, -0.02] | +0.02 [-0.02, +0.06] |
| paragraph-800/bm25+rerank | -0.08 [-0.15, -0.02] | -0.05 [-0.12, +0.02] | -0.05 [-0.10, -0.00] |
| paragraph-800/dense | -0.02 [-0.06, +0.02] | -0.02 [-0.07, +0.03] | -0.04 [-0.07, -0.02] |
| paragraph-800/hybrid+rerank | -0.05 [-0.10, +0.00] | -0.01 [-0.06, +0.04] | -0.03 [-0.07, +0.00] |

## Missed at 10 by the picked config (16)

- p001 (paraphrase): how do I build the fresh object through the parent and tweak it before handing it back
- p006 (paraphrase): why does counting from the end with a minus sign work on lists
- p013 (paraphrase): why is a lazy number progression cheaper to store than the equivalent array of values
- p028 (paraphrase): what turns an ordinary def into something that produces values lazily
- p036 (paraphrase): can reusing a variable trigger cleanup of the thing it used to point to
- p037 (paraphrase): saying that a list holds only integers in a signature
- p042 (paraphrase): how does the in operator work on a class that never implemented a containment hook
- p048 (scenario): can a variable name start with a digit
- p049 (paraphrase): why can't I add two arithmetic progressions together or multiply one
- p055 (paraphrase): human friendly text for an object that need not be runnable code
- p069 (paraphrase): is the middle value computed twice in a double inequality
- p070 (scenario): check whether a filename ends with any of several extensions
- p073 (scenario): do two identical constants always share the same object in memory
- p079 (paraphrase): difference between updating a value with the shorthand operator and writing it out in full
- p097 (paraphrase): spreading the contents of one collection into a new list literal
- p103 (paraphrase): are decimals typed in source code stored exactly
