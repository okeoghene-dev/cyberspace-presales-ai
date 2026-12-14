# RAG Restriction Level Benchmark Results

## CBT/EdTech (4 restriction levels)

| Metric | High 0.75 | Medium 0.5 | Low 0.25 | No Restriction |
|--------|-----------|------------|----------|----------------|
| Structure completeness | 5/5 | 3/5 | 4/5 | 5/5 |
| Proposal length | 4/5 | 3/5 | 4/5 | 5/5 |
| Section depth | 4/5 | 3/5 | 4/5 | 5/5 |
| Why Cyberspace quality | 4/5 | 4/5 | 3/5 | 4/5 |
| Infrastructure specs | 3/5 | 3/5 | 4/5 | 5/5 |
| Bill of Quantities | 3/5 | 2/5 | 4/5 | 5/5 |
| Hallucination | 4/5 | 3/5 | 2/5 | 3/5 |
| Client specificity | 4/5 | 4/5 | 4/5 | 5/5 |
| Template bleed | 5/5 | 5/5 | 5/5 | 5/5 |
| RAG source usage | 2/5 | 4/5 | 4/5 | 4/5 |
| **Total** | **38/50** | **34/50** | **36/50** | **46/50** |

The highest recorded CBT score was 46/50 without restriction. The low column adds to 38/50. See the [score check](evidence.md#retrieval-benchmark) for the discrepancy with the original 36/50.

## ERP/HRM (4 restriction levels)

| Metric | High 0.75 | Medium 0.5 | Low 0.25 | No Restriction |
|--------|-----------|------------|----------|----------------|
| Prompt 1 (ERP) | 32/40 | 29/40 | 22/40 | 30/40 |
| Prompt 2 (HRM) | 13/40 | 37/40 | 28/40 | 30/40 |
| **Combined** | **45/80** | **66/80** | **50/80** | **60/80** |

**ERP/HRM Verdict:** Medium 0.5 wins (66/80)
At 0.75 the HRM response contained 400 words and no references.

## Historical recommendations

| Workspace | Similarity Threshold | Restriction |
|-----------|---------------------|-------------|
| WS1 General | Medium 0.50 | Medium |
| WS2 EdTech/CBT | Medium 0.50 | No restriction |
| WS3 ERP | Medium 0.50 | Medium |
| WS4 Infra/Security | Medium 0.50 | Medium |

## Reported limitations

- High restriction produced an HRM response without references.
- Low restriction produced fabricated testimonials and quotations.
- Medium restriction led ERP/HRM. The scores do not establish a single best setting across all four workspaces.
- Unrestricted retrieval produced the longest CBT response and underpriced the ERP commercial section.
- The benchmark recorded repeated confusion over a regulatory acronym.
