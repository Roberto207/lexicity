# Compute

The graph, the validator, the tests and the app run on an ordinary laptop (this one has 7.4 GB of RAM and no NVIDIA GPU). Only batch generation and judging need a GPU, and they run on Kaggle's free tier.

## What was measured

| Job | Setup | Result |
|---|---|---|
| Writing sentences | Gemma 4 12B Q8, llama.cpp, T4 x2, 32 parallel requests | About 2,000 sentences in 21 to 22 minutes per notebook; about 12 GB used on each T4 |
| Judging sentences | Qwen 3.6 35B and Gemma 4 26B, T4 x2 | 11,443 items per judge, split into two notebooks, with no missing answer |

## How the jobs are built

- Each job is one self-contained script written by a `lexicity` command, with prompt, items and model revision inside it, so a run can be repeated.
- Output is a `.jsonl` file with one item per line. `lexicity generate load` validates it before anything reaches the graph.
- Content is generated once and stored. The app never needs a GPU.

## Known constraints

- Free GPUs can queue for hours. On 2026-12-26 Kaggle announced that [demand had exceeded capacity](https://www.kaggle.com/discussions/product-feedback/766456).
- Sessions are temporary, so results are downloaded at the end of each run.
- Phase 3 training on a free T4 has not been tested. The live model that Phase 4 needs has no solution yet.
