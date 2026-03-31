# Week 2: Simple GenAI Workflow

Video walkthrough: Add your unlisted YouTube or Vimeo link here before submission.

## Business Workflow

- Workflow chosen: drafting customer support refund responses for an e-commerce team
- Primary user: a support specialist who needs a fast first draft
- Input: a customer message plus lightweight order context such as item status, delivery status, and policy notes
- Output: a short email reply that explains the decision, sets expectations, and uses a calm professional tone
- Why this is valuable: support teams repeat this kind of writing many times per day, and a good first draft can save time while still requiring human review for policy and legal accuracy

## Repository Contents

- `app.py`: command-line prototype that calls the Gemini API
- `prompts.md`: initial prompt plus two revisions and short notes
- `eval_set.json`: stable evaluation set with six reusable test cases
- `report.md`: short write-up on results, tradeoffs, and deployment recommendation
