# Open Model Eval Lab
A new, independent, MIT-licensed, offline research prototype for comparing Arabic and English evidence-grounded responses from language models. It evaluates structured facts, abstention when evidence is insufficient, citation-ID validity, and unsupported claims. Results are grouped by language. It never sends network requests, accepts secrets, deploys services, or accesses any real customer data or company code.

## Run locally (Python 3.9+; standard library only)
```sh
python eval_lab.py cases.jsonl example_predictions.jsonl
python -m unittest -v
```

The four example cases and predictions are hand-authored synthetic fixtures; they are not actual performance measurements of any model. The evaluator measures citation-ID validity, not entailment. It uses exact structured fact matching, so it does not claim broad natural-language quality assessment.

## Planned research
Expand to 300 matched synthetic Arabic/English case pairs, compare abstention and evidence-grounding across model variants, report uncertainty and cost, and test paraphrase robustness. A future optional API adapter must use an independently capped grant-funded account, explicit opt-in and no paid fallback. The present prototype makes no API calls. No external data, personal records, production code or company infrastructure will be published or used.

## Output contract
Input cases and predictions are JSON Lines. Predictions contain id, status (answered or insufficient), facts (object), and citations (array of evidence IDs). Report overall and per-language exact fact accuracy, status accuracy, citation ID validity, unsupported-fact rate and coverage. Missing outputs count as incomplete. Citation validity is a structural check only; future human entailment review is separate.
