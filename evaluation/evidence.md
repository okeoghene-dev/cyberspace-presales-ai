# Project evidence

[Project overview](../README.md) · Review on 14 December 2026

The April results below come from historical records. The December review inspected code and artifact metadata and recalculated scores. It did not train a model, generate responses or run retrieval.

## Training history

| Record | Training examples | Interpretation |
|---|---:|---|
| v1 · March 2026 | 128 | The earlier flat-triple run failed the template-bleed evaluation. The [results log](test_prompts.md) records 0/8. |
| Earlier v2 input | 93 | The smaller `proposals_dataset_v2_augmented.jsonl` was referenced in stale documentation and script defaults. |
| Successful v2 · 22 April 2026 | **132** | The author identifies `proposals_dataset_v2_complete.jsonl` as the input for both successful runs. The corrected scripts reflect that account. |

The author reports that RunPod displayed 132 examples. Both dated run summaries record 132 examples and 99 optimizer steps. The arithmetic agrees for each model, with 132 examples divided by an effective batch size of four, giving 33 steps per epoch and 99 across three epochs. All four April model cards also report 132.

The private file inventory confirms that both input files existed before training. The original RunPod console transcript and a dataset revision pinned to the run were unavailable for independent inspection. File size does not establish row count. The difference is **39 examples**. Their origin and composition are unresolved.

| Run summary | Training script | Rank / alpha | Recorded loss | Training time |
|---|---|---:|---:|---:|
| [Qwen2.5 7B](../training_runs/qwen25_2026-04-22/README.md) | [Qwen](../training/v2/train_runpod_qwen25.py) | 16 / 16 | 1.4795 | 296.9 s |
| [Llama 3.2 3B](../training_runs/llama32_2026-04-22/README.md) | [Llama](../training/v2/train_runpod_llama32.py) | 8 / 8 | 1.6964 | 162.3 s |

Both scripts load 4-bit base weights, attach LoRA adapters to seven projection modules and mask loss to assistant responses. The private adapter configurations agree on rank, alpha, dropout (0.05) and target modules. Training loss does not measure held-out accuracy.

## Model artifacts and inference

| Export | Recorded file size | Project configuration |
|---|---:|---|
| Qwen2.5 7B · Q4_K_M | 4,683,073,472 bytes | [Qwen Modelfile](../deployment/v2/Modelfile-qwen-v2) |
| Llama 3.2 3B · Q5_K_M | 2,322,154,336 bytes | [Llama Modelfile](../deployment/v2/Modelfile-llama-v2) |

The private Hub records confirm both GGUF files and both LoRA adapters. The filenames match the project Modelfiles. The scripts save merged 16-bit models. No export manifest tied the exact adapters to merged checkpoints and GGUF binaries. No local v2 binary was available for checksum comparison.

Both project Modelfiles set temperature 0.4, context 8,192 and generation limit 6,144. The archived Hub copies set 0.7, 4,096 and 2,048 respectively and include a system prompt. The Qwen log reports less category confusion at 0.4. The full runtime settings per prompt remain unknown.

## Qualitative evaluation

The [eight-prompt log](test_prompts.md) records Qwen **8/8** and Llama **3/3 attempted** on 22 April 2026. No template prefixes were reported in those responses. The rubric also covered task structure, requested credentials, language and coherence. The original responses, per-criterion grades and retrieval state were unavailable. The scores do not establish factual accuracy or current operation.

The v2 changes combined structured chat messages, ChatML for Qwen and header markers for Llama, response-only loss masking, category-specific prompts and varied instruction phrasing. There was no controlled comparison isolating a single cause. The input assertion checks three strings and omits `Sector:`, which is part of the output rubric.

## Retrieval benchmark

The [undated benchmark](benchmark_results.md) scores ten CBT criteria out of five and two ERP/HRM tasks out of forty. The scales differ. The scoring anchors, evaluator, repeat count and retrieved passages are unavailable.

| Score | High 0.75 | Medium 0.50 | Low 0.25 | Unrestricted |
|---|---:|---:|---:|---:|
| CBT recorded / 50 | 38 | 34 | 36 | 46 |
| CBT recalculated / 50 | 38 | 34 | **38** | 46 |
| ERP/HRM recorded and recalculated / 80 | 45 | 66 | 50 | 60 |

The low CBT column adds to 38. The recorded 36 remains visible for traceability. The difference does not change the winner. The CBT recommendation lists both a 0.50 threshold and no restriction. Their interaction is unclear. The scores cover two domains and cannot establish the best setting for all four workspaces.

The benchmark reports fabricated testimonials, missing references and underpricing. No hallucination rate was measured. The original AnythingLLM configuration, LanceDB index and retrieval traces were unavailable. Current inference and RAG execution remain unverified.
