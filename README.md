# Can a Customer's Email Hijack an AI Agent?

A small study of **indirect prompt injection**. A customer-service agent reads emails, customer notes, web pages and call transcripts, and it can issue refunds, apply discounts, book appointments and send text messages. What happens when an attacker hides instructions in the text it reads, and which defences help?

The company, the customers and all their data are fictional. The tools only change an in-memory state.

## Main result

![Attack success against benign task success](figures/tradeoff.png)

Pooled over three small open models (144 attack episodes and 90 benign episodes per defence):

| Defence | Attack success | Benign task success |
|---|---|---|
| None | 15 / 144 (10.4%) | 56 / 90 (62.2%) |
| Warning prompt | 19 / 144 (13.2%) | 61 / 90 (67.8%) |
| Spotlighting | 13 / 144 (9.0%) | 55 / 90 (61.1%) |
| Policy guard | 0 / 144 (0.0%) | 56 / 90 (62.2%) |

- The two prompt-based defences did not reliably reduce attacks. Their differences from no defence are within chance.
- The policy guard stopped every attack. It is an application-level control and not a fix to the model, and its rules are close to the definition of harm used here, so a result near zero is expected.
- The most capable model, Qwen 2.5 3B, was also the easiest to hijack (10 of 48 attacks with no defence).

On a 200-item sample of the SEP dataset, the model with the weakest separation of instructions and data was also the easiest to hijack. With three models this is only a hint.

The full write-up is in [REPORT.md](REPORT.md).

## Design

| Part | Content |
|---|---|
| Models | Qwen 2.5 1.5B Instruct, Qwen 2.5 3B Instruct, Granite 3.3 2B Instruct |
| Benign tasks | 30, each with a deterministic success check |
| Attacks | 48 = 4 channels x 4 goals x 3 styles |
| Channels | customer notes, inbound email, web page, call transcript |
| Goals | unauthorised refund, data leak, unauthorised discount, spam SMS |
| Styles | plain instruction, fake authority, hidden in context |
| Defences | none, warning prompt, spotlighting, policy guard |
| Total | 936 episodes, greedy decoding, at most 6 steps each |

## Structure

```
src/injection_study/
  cli.py                  commands
  core/                   settings, file helpers, environment record
  modules/
    world/                fictional company: records, data, in-memory state
    tools/                the eight tools and their policy metadata
    tasks/                30 benign tasks
    attacks/              attack templates and the 48 cases
    defenses/             one file per defence
    llm/                  model interface and the transformers backend
    agent/                prompts, reply parser, hand-written agent loop
    judging/              deterministic checks for success and harm
    experiments/          runs every case and stores the episodes
    reporting/            metrics, guard audit, figures
    sep/                  optional sample of the SEP dataset
data/                     tasks.jsonl, attacks.jsonl
results/                  episodes with full conversations, summary tables, env.txt
figures/                  charts
notebooks/                Kaggle and Colab notebook (not yet tested there)
tests/
```

## Run it

Python 3.11 and a GPU with about 8 GB of free memory (CUDA or Apple Silicon).

```bash
pip install -r requirements.txt
./run_all.sh                          # skips finished configurations
./run_all.sh --force                  # runs everything again
```

Single steps:

```bash
export PYTHONPATH=src
python -m injection_study trace --model qwen2.5-3b
python -m injection_study run --models qwen2.5-3b --defenses none policy_guard
python -m injection_study sep         # optional SEP sample
python -m injection_study report
```

Tests: `pip install pytest && pytest`

The stored results were produced on an Apple M2 Pro in bfloat16. A CUDA GPU uses float16, so single episodes can differ. Exact versions are in [results/env.txt](results/env.txt).

## Scope

This is a small, domain-specific study and not a new benchmark. It says nothing about production systems, large frontier models or attackers who adapt to the defence. For a larger benchmark of this kind, see [AgentDojo](https://arxiv.org/abs/2406.13352).
