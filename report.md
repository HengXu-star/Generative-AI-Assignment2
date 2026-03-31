# Report: Customer Support Refund Drafting Prototype

## Business Use Case

I chose a customer support workflow: drafting first-pass responses to refund and delivery complaints for an e-commerce company. The user is a support specialist who receives a customer message plus basic order context. The system produces a short draft email that explains the next step, stays within policy, and flags risky cases for human review. This workflow is attractive because support writing is repetitive, time-sensitive, and expensive when handled entirely from scratch.

## Model Choice

I used Groq's API with the `llama-3.1-8b-instant` model because the assignment allowed any LLM provider and I needed a reliable workflow after running into quota issues with Google AI Studio and zero available API credits on OpenAI. I chose Groq because it offers a free tier and an OpenAI-compatible API format, and I chose this model because it is optimized for fast text generation and worked more reliably than a reasoning-heavy model for short structured drafting tasks.

## Baseline vs. Final Design

My baseline design was a short generic prompt asking the model to write a polite support response. That version produced fluent text, but it also exposed the main weakness of LLMs in this kind of workflow: it could sound convincing even when it did not have enough evidence. In some evaluation cases it was too willing to imply refunds, shipping outcomes, or policy interpretations that were not fully supported by the input.

The final design added five controls: grounding to provided facts only, explicit instructions not to over-promise, escalation rules for safety or legal-risk scenarios, a request for minimal missing information, and a structured output format with risk flags and a human-review field. Compared with the baseline, the final version was more cautious, more consistent across cases, and easier to evaluate. It still produced usable drafts in normal cases, but it better separated routine cases from cases that should be reviewed by a person.

## Remaining Failure Modes

This prototype still requires human review. The biggest risks are policy edge cases, emotionally charged messages, and any prompt where the customer asks for medical, legal, or financial guidance. The model can also sound more confident than it should when context is incomplete. Even with a better prompt, the system should not be trusted to make irreversible decisions on refunds or exceptions without a human checking the draft.

## Deployment Recommendation

I would recommend deploying this workflow only as a drafting assistant, not as an autonomous support agent. It should be used when a human agent remains in the loop, especially for refunds, final-sale disputes, chargeback threats, or safety complaints. A reasonable deployment would require clear policy retrieval, logging, and a mandatory review step before any message is sent. Under those conditions, the tool could save time while still keeping accountability with the support team.
