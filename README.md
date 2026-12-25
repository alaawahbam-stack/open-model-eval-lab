# Open Model Eval Lab
A new, independent, MIT-licensed, offline research prototype for comparing Arabic and English evidence-grounded responses from language models. It evaluates structured facts, abstention when evidence is insufficient, citation-ID validity, and unsupported claims. Results are grouped by language. It never sends network requests, accepts secrets, deploys services, or accesses any real customer data or company code.

## Run locally (Python 3.9+; standard library only)
```sh
python eval_lab.py cases.jsonl example_predictions.jsonl
python -m unittest -v
```

The four example cases and predictions are hand-authored synthetic fixtures; they are not actual performance measurements of any model. The evaluator measures citation-ID validity, not entailment. It uses exact structured fact matching, so it does not claim broad natural-language quality assessment.

## Planned research
Broaden the 300 matched synthetic Arabic/English case pairs with diverse templates, compare abstention and evidence-grounding across model variants, report uncertainty and cost, and test paraphrase robustness. A future optional API adapter must use an independently capped grant-funded account, explicit opt-in and no paid fallback. The present prototype makes no API calls. No external data, personal records, production code or company infrastructure will be published or used.

## Output contract
Input cases and predictions are JSON Lines. Predictions contain id, status (answered or insufficient), facts (object), and citations (array of evidence IDs). Report overall and per-language exact fact accuracy, status accuracy, citation ID validity, unsupported-fact rate and coverage. Missing outputs count as incomplete. Citation validity is a structural check only; future human entailment review is separate.

## v0.2: matched bilingual benchmark
Generate 300 deterministic matched pairs (600 cases, half answerable and half insufficient):
```sh
python paired_benchmark.py generate benchmark.jsonl --pairs 300
python paired_benchmark.py report benchmark.jsonl predictions.jsonl
python -m unittest -v
```
The report adds paired exact status-and-facts counts (both correct, Arabic only, English only, neither) and the Arabic-minus-English difference. Missing predictions are incorrect. It also retains the original evaluator's metrics; citation validity is not part of the paired exact score. The benchmark generator uses six hand-written synthetic template families, so the 300 pairs are not 300 independent linguistic designs, and the results cannot be generalized to real-world model behavior. Reference fixtures validate the evaluator, not any LLM. No network, model, credentials or commercial data are used. Future work: independently review translations, expand template diversity, and run real comparisons only if explicitly funded and capped.
