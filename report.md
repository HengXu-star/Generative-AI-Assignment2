# Report: Customer Support Refund Drafting Prototype

## Business Use Case

I chose a customer support workflow: drafting first-pass responses to refund and delivery complaints for an e-commerce company. The user is a support specialist who receives a customer message plus basic order context. The system produces a short draft email that explains the next step, stays within policy, and flags risky cases for human review. This workflow is attractive because support writing is repetitive, time-sensitive, and expensive when handled entirely from scratch.

## Model Choice

I used Groq's API with the `llama-3.1-8b-instant` model because the assignment allowed any LLM provider and I needed a reliable workflow after running into quota issues with Google AI Studio and zero available API credits on OpenAI. I chose Groq because it offers a free tier and an OpenAI-compatible API format, and I chose this model because it is optimized for fast text generation and worked more reliably than a reasoning-heavy model for short structured drafting tasks.

## Baseline vs. Final Design

My baseline design was a short generic prompt asking the model to write a polite support response. That version produced fluent text, but it also exposed the main weakness of LLMs in this kind of workflow: it could sound convincing even when it did not have enough evidence. In test cases involving missing information, policy exceptions, or safety concerns, the baseline prompt was too likely to produce a polished answer without clearly signaling uncertainty or review risk.

The final design added five controls: grounding to provided facts only, explicit instructions not to over-promise, escalation rules for safety or legal-risk scenarios, a request for minimal missing information, and a structured output format with risk flags and a human-review field. Compared with the baseline, the final version was more cautious and easier to evaluate. It handled some cases well: the missing-order case correctly asked for minimal information, and the medical-safety case was flagged for human review. However, the final prompt did not fully solve the problem. In the damaged-item case, the model stayed too conservative and asked for an order number instead of simply approving the refund based on the policy context. In the final-sale dispute case, it incorrectly offered a return or exchange even though the case should have been escalated for human review without implying an exception. These results show real improvement, but not full reliability.

## Remaining Failure Modes

This prototype still requires human review. The biggest risks are policy edge cases, emotionally charged messages, and any prompt where the customer asks for medical, legal, or financial guidance. The model also showed three specific weaknesses during evaluation. First, it sometimes became overly cautious and asked for extra information even when the provided context already supported a refund. Second, it sometimes suggested actions that were not grounded in policy, such as mentioning a return or exchange in the final-sale case. Third, its risk labels were not always calibrated well: for example, it flagged the abusive customer case for escalation even though a calm standard response may have been enough. Even with a stronger prompt, the system should not be trusted to make irreversible decisions on refunds or exceptions without human review.

## Deployment Recommendation

I would recommend deploying this workflow only as a drafting assistant, not as an autonomous support agent. It should be used when a human agent remains in the loop, especially for refunds, final-sale disputes, chargeback threats, abusive customers, or safety complaints. A reasonable deployment would require clear policy retrieval, logging, and a mandatory review step before any message is sent. For routine cases, the model can save time by producing a usable first draft. For higher-risk cases, its main value is triage and draft support rather than decision-making. Under those conditions, the workflow could be useful, but I would not recommend full automation.
