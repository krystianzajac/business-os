# Business playbook design kit v1.0

## Purpose
Use this kit to commission compatible autonomous functional playbooks in separate conversations. It is a design/authoring kit, not deployed agent middleware or a replacement for Coding v6.10 or GTM v1.1.

## How to use
1. Open a new conversation for each function. Attach the complete Coding v6.10 ZIP, GTM v1.1 ZIP and COMMON_ARCHITECTURE.md from this kit. For Quality also attach Operations when available; for Executive include other available functions. Attach the relevant file from PROMPTS/ or paste its entire text. Each already includes the master prompt; do not append it again.
2. Ask the session to implement the prompt and return a reviewed ZIP. Use private business configuration only when needed; keep public playbooks neutral. Avoid attaching operational secrets or private data.
3. Review proposed core changes and integration evidence centrally before adopting any new shared version. Do not automatically upgrade live teams. Later align Coding and GTM via separately reviewed migration.

## Recommended development order
- Establish COMMON_ARCHITECTURE.md v0.1 and a lightweight executive delegation/source-of-truth charter now. Do not build a central runtime yet.
- Wave 1: CX and Finance in parallel; Ops and PM can begin with the common interfaces. Develop Quality alongside Ops, finalise interface after Ops draft. Keep existing GTM and Coding operating under their current versions.
- Wave 2: Product & Innovation, full Executive, Legal & Compliance and IT & Cybersecurity (IT/security foundations and financial governance required before live actions, regardless of authoring order).
- Wave 3: People & Culture; optional Hardware/Systems Engineering for physical-product companies (bring forward where relevant); optional specialist modules as needed. Consolidate and harden common core iteratively using actual field evidence, rather than waiting for all playbooks or forcing all functions to run their own infrastructure.

## Boundaries
QMS under Ops but independent holds and direct escalation; PM horizontal, not another approver; Product what/why, Engineering how; GTM commercial relationship and CX service outcomes with shared contact rules; Finance ledger/commitments, independently delegated payment/signature authority; IT owns shared runtime/security; data governance and knowledge are shared capabilities with domain-owned records. Executive coordinates, not an all-powerful agent. Optional hardware engineering distinguishes physical-product R&D from software development.

## Contents
- COMMON_ARCHITECTURE.md: proposed common contract (v0.1).
- MASTER_PROMPT.md: reusable base; included verbatim in each full prompt.
- PROMPTS/: 12 complete copy-ready commissioning prompts, including optional hardware and common core.
- MANIFEST.sha256: file hashes.

No live controls have been tested for this design kit. It contains commissioning drafts and a proposed contract, not completed new functional playbooks. All operational deployment requires local validation.
