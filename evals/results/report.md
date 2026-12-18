# Results

100 questions, 57 topics. Config picked on dev: **paragraph-800/dense+rerank**

## All questions

| config | recall@1 | recall@5 | recall@10 | recall@budget | mrr | ndcg@10 |
|---|---|---|---|---|---|---|
| fixed-400/bm25 | 0.38 | 0.59 | 0.66 | 0.66 | 0.47 | 0.50 |
| fixed-400/bm25+rerank | 0.39 | 0.60 | 0.69 | 0.69 | 0.48 | 0.52 |
| fixed-400/dense | 0.43 | 0.65 | 0.74 | 0.74 | 0.52 | 0.56 |
| fixed-400/dense+rerank | 0.45 | 0.67 | 0.76 | 0.76 | 0.54 | 0.58 |
| fixed-400/hybrid | 0.43 | 0.60 | 0.78 | 0.78 | 0.52 | 0.57 |
| fixed-400/hybrid+rerank | 0.45 | 0.66 | 0.77 | 0.77 | 0.54 | 0.58 |
| fixed-800/bm25 | 0.52 | 0.67 | 0.73 | 0.67 | 0.58 | 0.61 |
| fixed-800/bm25+rerank | 0.51 | 0.69 | 0.72 | 0.69 | 0.58 | 0.61 |
| fixed-800/dense | 0.53 | 0.75 | 0.81 | 0.75 | 0.61 | 0.65 |
| fixed-800/dense+rerank | 0.57 | 0.76 | 0.83 | 0.76 | 0.65 | 0.68 |
| fixed-800/hybrid | 0.52 | 0.71 | 0.82 | 0.71 | 0.60 | 0.64 |
| fixed-800/hybrid+rerank | 0.52 | 0.71 | 0.82 | 0.71 | 0.61 | 0.65 |
| fixed-1600/bm25 | 0.51 | 0.67 | 0.77 | 0.58 | 0.58 | 0.62 |
| fixed-1600/bm25+rerank | 0.50 | 0.69 | 0.77 | 0.61 | 0.59 | 0.63 |
| fixed-1600/dense | 0.54 | 0.76 | 0.83 | 0.63 | 0.62 | 0.67 |
| fixed-1600/dense+rerank | 0.59 | 0.75 | 0.82 | 0.65 | 0.66 | 0.69 |
| fixed-1600/hybrid | 0.53 | 0.71 | 0.78 | 0.62 | 0.61 | 0.65 |
| fixed-1600/hybrid+rerank | 0.56 | 0.72 | 0.80 | 0.65 | 0.63 | 0.67 |
| paragraph-800/bm25 | 0.46 | 0.67 | 0.74 | 0.68 | 0.55 | 0.60 |
| paragraph-800/bm25+rerank | 0.49 | 0.69 | 0.75 | 0.69 | 0.57 | 0.61 |
| paragraph-800/dense | 0.46 | 0.73 | 0.84 | 0.75 | 0.58 | 0.64 |
| paragraph-800/dense+rerank | 0.55 | 0.75 | 0.87 | 0.78 | 0.64 | 0.69 |
| paragraph-800/hybrid | 0.51 | 0.73 | 0.82 | 0.74 | 0.59 | 0.65 |
| paragraph-800/hybrid+rerank | 0.52 | 0.72 | 0.82 | 0.75 | 0.60 | 0.65 |

## Picked config by split and category

| config | recall@1 | recall@5 | recall@10 | recall@budget | mrr | ndcg@10 |
|---|---|---|---|---|---|---|
| dev | 0.52 | 0.76 | 0.84 | 0.78 | 0.62 | 0.68 |
| test | 0.58 | 0.74 | 0.90 | 0.78 | 0.65 | 0.71 |
| keyword | 0.82 | 0.97 | 1.00 | 0.97 | 0.88 | 0.91 |
| scenario | 0.45 | 0.74 | 0.93 | 0.79 | 0.58 | 0.66 |
| paraphrase | 0.17 | 0.28 | 0.44 | 0.33 | 0.23 | 0.28 |

## One change at a time from the picked config, all questions

Difference = variant minus picked, with a 95% bootstrap interval.

| variant | recall@10 | recall@budget | mrr |
|---|---|---|---|
| fixed-400/dense+rerank | -0.11 [-0.18, -0.05] | -0.02 [-0.09, +0.05] | -0.09 [-0.16, -0.03] |
| fixed-800/dense+rerank | -0.04 [-0.08, -0.01] | -0.02 [-0.08, +0.03] | +0.01 [-0.03, +0.06] |
| fixed-1600/dense+rerank | -0.05 [-0.10, +0.00] | -0.13 [-0.21, -0.05] | +0.02 [-0.03, +0.07] |
| paragraph-800/bm25+rerank | -0.12 [-0.20, -0.05] | -0.09 [-0.17, -0.01] | -0.07 [-0.12, -0.02] |
| paragraph-800/dense | -0.03 [-0.08, +0.01] | -0.03 [-0.08, +0.02] | -0.06 [-0.10, -0.02] |
| paragraph-800/hybrid+rerank | -0.05 [-0.10, +0.00] | -0.03 [-0.09, +0.03] | -0.04 [-0.07, -0.00] |

## Missed at 10 by the picked config (13)

- p006 (paraphrase): why does counting from the end with a minus sign work on lists
- p028 (paraphrase): what turns an ordinary def into something that produces values lazily
- p036 (paraphrase): can reusing a variable trigger cleanup of the thing it used to point to
- p037 (paraphrase): saying that a list holds only integers in a signature
- p042 (paraphrase): how does the in operator work on a class that never implemented a containment hook
- p048 (scenario): can a variable name start with a digit
- p055 (paraphrase): human friendly text for an object that need not be runnable code
- p069 (paraphrase): is the middle value computed twice in a double inequality
- p070 (scenario): check whether a filename ends with any of several extensions
- p073 (scenario): do two identical constants always share the same object in memory
- p079 (paraphrase): difference between updating a value with the shorthand operator and writing it out in full
- p097 (paraphrase): spreading the contents of one collection into a new list literal
- p103 (paraphrase): are decimals typed in source code stored exactly
