# RAG Restriction Level Benchmark Results

## CBT/EdTech — Covenant University + ICAN (4 restriction levels)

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

**CBT Verdict:** No restriction wins (46/50)

## ERP/HRM — Dangote Cement + Anambra State (4 restriction levels)

| Metric | High 0.75 | Medium 0.5 | Low 0.25 | No Restriction |
|--------|-----------|------------|----------|----------------|
| Prompt 1 (ERP) | 32/40 | 29/40 | 22/40 | 30/40 |
| Prompt 2 (HRM) | 13/40 | 37/40 | 28/40 | 30/40 |
| **Combined** | **45/80** | **66/80** | **50/80** | **60/80** |

**ERP/HRM Verdict:** Medium 0.5 wins (66/80)
High 0.75 catastrophically failed Anambra prompt — zero references, 400 words only.

## Final Recommended Configuration

| Workspace | Similarity Threshold | Restriction |
|-----------|---------------------|-------------|
| WS1 General | Medium 0.50 | Medium |
| WS2 EdTech/CBT | Medium 0.50 | No restriction |
| WS3 ERP | Medium 0.50 | Medium |
| WS4 Infra/Security | Medium 0.50 | Medium |

## Key Findings
- High 0.75 threshold is unreliable — produces zero RAG references for complex prompts
- Low 0.25 invents fake client testimonials and fabricated quotes — dangerous for presales
- Medium 0.50 provides best RAG grounding across all workspace types
- No restriction produces longest output for CBT but underprices Commercial Framework in ERP
- NDPC consistently misidentified — add full name on first mention in all system prompts
