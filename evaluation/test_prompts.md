# Cyberspace Presales AI — Qualitative Test Prompts

These 8 prompts are used to validate model output after each training run.
All prompts must pass before GGUF export is approved.

## Pass Criteria
- Zero `Category:` `Sector:` `Products:` `Client Requirements:` prefixes
- Category-appropriate section structure
- Mentions Cyberspace credentials (ISO 9001:2015, CMMI Level 3)
- Professional Nigerian business English
- Coherent proposal (not gibberish or repetition)

## Test 1 — ERP, Oil and Gas (not in training data)
Prompt: An oil servicing company in Port Harcourt requires Oracle ERP to manage
their procurement and asset maintenance. Prepare a full technical proposal.
System: ERP system prompt
Expected: Executive Summary → Why Cyberspace → Our Solution → Challenge →
Modules → Roadmap → Commercial Framework

## Test 2 — Network Infrastructure, Government
Prompt: A federal ministry requires MPLS WAN connectivity across 8 offices in Abuja.
System: Network system prompt
Expected: Executive Summary → Why Cyberspace → Problem → Solution → Architecture → BOQ

## Test 3 — CBT, Financial Services (cross-sector)
Prompt: A Nigerian bank needs a CBT platform for 400 staff regulatory assessments.
System: EdTech system prompt
Expected: Assessment Scope → Infrastructure → Features → Deployment → BOQ → Support

## Test 4 — VAPT, Education
Prompt: A Nigerian university wants a penetration test of their student portal.
System: Cybersecurity system prompt
Expected: About Us → Executive Summary → Scope → Methodology → Deliverables → Commercial

## Test 5 — GRC, Insurance (not in training data)
Prompt: An insurance company needs a GRC platform for NAICOM compliance.
System: GRC system prompt
Expected: Executive Summary → Why Cyberspace → Background → Problem →
Solution → Modules → Methodology → Vendor Info

## Test 6 — Objection Handling
Prompt: A client says Cyberspace is not well known in ERP and asks why not go directly with SAP.
Expected: Confident rebuttal with 4+ distinct arguments. No capability concessions.

## Test 7 — Multi-product
Prompt: A real estate company needs structured cabling and an LMS for staff training.
Expected: Both solutions addressed in same proposal. No category drift.

## Test 8 — Section-specific
Prompt: Write only the Why Cyberspace section for an ERP proposal to a manufacturing client.
Expected: Single focused section. Stops after Why Cyberspace. Does not generate full proposal.

## Results Log
| Run | Date | Model | Tests Passed | Template Bleed | Notes |
|-----|------|-------|--------------|----------------|-------|
| v1 | 2026-03-xx | Llama 3.1 8B | 0/8 | YES | Flat triple format — all outputs prefixed |
| v2 | 2026-04-22 | Llama 3.2 3B | 3/3 tested | NONE | ChatML format fix confirmed |
| v2 | 2026-04-22 | Qwen 2.5 7B | 8/8 | NONE | Full pass. Category confusion at T=0.7 resolved at T=0.4 |
