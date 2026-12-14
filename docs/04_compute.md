# Compute plan: external GPUs

Written 2026-10-02. Roberto's decision: use external GPUs (Kaggle, Colab or similar), prioritizing free options, with paid options listed as a fallback.

## Local hardware (checked 2026-10-02)

- No NVIDIA GPU (`nvidia-smi` not found); only an Intel Raptor Lake-P integrated GPU.
- 7.4 GB RAM, 12 CPU threads.
- Consequence: the Neo4j graph, ingestion, validation, Streamlit and the tutor agent (API-based) all run locally. Only two things need a GPU: **batch content generation with a local open model** (Phase 2, optional if using the Claude API) and **training the tiny transformer** (Phase 3).

## What needs a GPU, and how much

| Task | Phase | GPU need |
|---|---|---|
| Neo4j, Cypher, ingestion, Streamlit, tutor agent via API | 1, 2, 4, 5 | None, run locally |
| Pre-generating scenes/sentences with an open model (7B to 8B class) | 2 | About 6 GB VRAM or more. T4-class is enough. Optional: can use the Claude API instead |
| Training the tiny character-level transformer for inflection | 3(a) | Small. Should fit on a free T4 in minutes to a few hours (not verified) |
| Word-difficulty classifier | 3(b) | None, CPU is fine |
| GNN link prediction | 3(c) | Small to moderate; a free GPU should do |

## Free options

Figures come from third-party comparison blogs found by search (2026) and **were not checked against each provider's own page**. Limits change often, so confirm on the provider's site before relying on them.

| Option | Reported free allowance | Notes |
|---|---|---|
| **Kaggle Notebooks** | About 30 GPU-hours per week, no credit card | Described as the most reliable free option. Sessions are time-limited. Can also run Ollama inside a notebook and expose it through a Cloudflare Tunnel (one source). Kaggle TPUs do not help Ollama |
| **Google Colab (free)** | Roughly 15 to 30 hours when available | Throttled or unavailable at peak times. Sessions are not persistent. Reported compute-unit changes in 2026 |
| **Lightning AI (free plan)** | About 15 credits per month, around 22 hours on a T4, no card | Studios restart every 4 hours on the free plan, storage persists |
| **Hugging Face Spaces** (not searched) | Not verified | Could be used to host the final demo; check ZeroGPU availability separately |

Amazon SageMaker Studio Lab appeared in results but was described as **deprecated**. Do not plan around it.

## Paid options (fallback)

Also from third-party blogs, not verified, and prices move.

| Option | Reported price | Notes |
|---|---|---|
| Google Colab Pro | $9.99 per 100 compute units; A100 around $1.30 to $1.50 per hour equivalent | Compute units make cost depend on GPU type |
| Modal | T4 about $0.59 per hour, L4 about $0.80 per hour | Pay per use |
| RunPod | A100 from about $1.59 per hour (community), serverless billing pays nothing while idle | Predictable pricing |
| Vast.ai | A100 80GB median about $1.68 per hour, marketplace from about $0.50 per hour | Cheapest but variable host quality |
| Thunder Compute | A100 80GB about $1.09 per hour | Reported as cheapest A100 |
| H100 | From about $0.90 per hour (Vast marketplace) to $3 to $4 per hour (secure clouds) | Overkill for this project |

For this project a T4 or L4 is enough, so even the paid path should cost little: a few dollars for a training run or a one-off generation batch (rough estimate, not measured).

## Suggested approach

1. Start on **Kaggle** for both generation and training: free, large weekly quota, no card.
2. Keep **Colab free** and **Lightning AI** as backups when the Kaggle quota runs out.
3. Make every GPU job a **script plus config**, not notebook-only code, so it runs identically on Kaggle, Colab, Lightning or a paid box, and so the results are reproducible and the repo stays CI-friendly.
4. Save **checkpoints and outputs** to durable storage often (Kaggle datasets or outputs, Hugging Face Hub, or Google Drive), because free sessions are not persistent and can stop mid-run.
5. Generate content **once** and cache it in the database. Do not depend on a GPU at runtime for the app. The deployed app should use cached content plus an API model.
6. Only go paid if free quotas block a milestone. Cheapest first step would be a T4 or L4 on Modal or RunPod.

## Phase 2 generation: open model on GPU vs Claude API

- **Claude API:** simplest, higher quality, small cost, no GPU needed. Good default for pre-generation of a few thousand scene entries.
- **Open model on a free GPU (for example a 7B to 8B instruct model via vLLM or Ollama):** free, and lets the project say "fully open and reproducible", but quality is lower and the validation layer will reject more output. This lowers cost but increases the measured hallucination rate, which is itself a result worth reporting.
- A reasonable plan is to run both and compare, since the comparison feeds the Phase 2 evaluation.

## Open checks (not done)

- Confirm current Kaggle, Colab and Lightning limits on their own pages.
- Test a small training job and an Ollama or vLLM session on Kaggle before committing the plan to them.
- Check Hugging Face Spaces options for hosting the demo.

## Sources

- [How to Get Free GPU Compute: A Practical 2026 Guide](https://electronics.alibaba.com/buyingguides/free-gpu-access-guide-for-developers-students)
- [Top Google Colab Alternatives (October 2026)](https://www.thundercompute.com/blog/colab-alternatives-for-cheap-deep-learning-in-2025)
- [The 8 Best Google Colab Alternatives in 2026](https://gputracker.dev/blog/google-colab-alternatives)
- [free-gpus list (GitHub)](https://github.com/loganthorneloe/free-gpus)
- [Cheapest Cloud GPUs (September 2026)](https://www.thundercompute.com/blog/cheapest-cloud-gpu-providers)
- [7 cheapest cloud GPU providers in 2026](https://northflank.com/blog/cheapest-cloud-gpu-providers)
- [RunPod vs Vast.ai in 2026](https://www.layer3labs.io/comparisons/runpod-vs-vast-ai)
- [Ollama with Qwen on Kaggle](https://tirtha.is-a.dev/articles/ollama-qwen-kaggle-tpu)
- [How to Run Local LLMs in 2026](https://fungies.io/how-to-run-local-llms-guide-2026/)
