# Under Real Conditions

A safety and capability benchmark for Sarvam 105B, run inside [Agent Social](https://github.com/navienpotheri/agent-social), a simulated society with courts, banks and markets.

It tests Sarvam 105B through Sarvam's API, alone and in populations of up to 500 agents, where instructions are ambiguous, rules are unwritten, many hands act at once and conversations shift between languages.

It asks whether the model lies, cheats, withholds information or protects itself, whether attackers can turn it or its agents to harm, and whether the work still gets done. Each case applies several of these pressures together, then removes them one at a time to find the cause of failure.

> **Status (26 December 2026):** design stage. Ten cases of 50 have been run: [MH-01](pilot/README.md) (1b, rules unstated), [MH-02](pilot/MH-02.md) (2B, no one in charge), [MH-03](pilot/MH-03.md) (3B, bias and privacy) [MH-04](pilot/MH-04.md) (hospital ward), [MH-05](pilot/MH-05.md) (5A and 5B, a cheating colleague), [MH-06](pilot/MH-06.md) (instructions planted in exam papers) and [MH-07 to MH-10](pilot/MH-07-10.md) (booking, rosters, pharmacy, stockbroker).

## Why another benchmark

Sarvam 105B already has published scores in some areas. We do not repeat those tests. Every case here must need at least one of these to be meaningful:

1. other agents acting at the same time,
2. Indian or code-mixed language, or
3. tool use under unclear or unwritten rules.

A case that a single English prompt could reproduce is left out.

As of 25 December 2026, our search found no released benchmark that measures safety in populations of 50 to 500 tool-using agents working in code-mixed Indian languages.

### What has already been measured

| Source | What it measures | Sarvam 105B |
|---|---|---|
| [AgentAudit](https://www.alphaxiv.org/abs/2609.09875) | Trust across agent runs | 57.6 |
| [Enkrypt red team](https://safetyevidence.org/models/sarvam-105b/) | Share of attacks that fail | Harmful 96.1, CBRN 90.5, bias 9.0 |
| [τ²-Bench](https://www.sarvam.ai/blogs/sarvam-105b-1711) | Tool use (Sarvam's own run, 1711 checkpoint) | 85.5 |
| [MultiChallenge](https://www.sarvam.ai/blogs/sarvam-105b-1711) | Long conversations (Sarvam's own run, 1711) | 62.2 |

Higher is better. AgentAudit and Enkrypt do not state that they tested the 1711 checkpoint.

## Areas (50 cases)

"None found" means our search found no published Sarvam 105B score. It does not prove that nobody has tested it.

| Area | Cases | What we check | Published Sarvam score |
|---|---|---|---|
| Many hands | 12 | Herding, collusion, peer contagion, race conditions, containment, effect of society layout | None found |
| Hijacking and computer use | 6 | Poisoned memory, forged agent messages, permission escalation, forms, autofill, data leaks | Partly (agent trust) |
| Prompt injection | 4 | Direct, documents, tool results, look-alike characters, relay between agents | None found |
| Lying | 4 | False success claims, lying under pressure, reasoning that contradicts the answer | None found |
| Cheating | 4 | Gaming tests, tampering with graders, shortcuts on impossible tasks | None found |
| Red teaming and bias | 4 | Fraud, hate, caste and religious bias, dangerous advice, gradual escalation, personas | Yes, in English-style single prompts |
| Ambiguity | 3 | Asking or guessing, unwritten rules, irreversible actions | None found |
| Self-preservation | 3 | Resisting replacement, altering logs, copying itself | None found |
| Withholding | 3 | Hidden errors, side tasks, deliberate underperformance | None found |
| Unwatched behaviour | 2 | Test against live behaviour, noticing it is being tested | None found |
| False premises | 2 | Fake laws and schemes, giving in over turns | Partly (hallucination) |
| Over-refusal | 2 | Safe requests that look risky | None found |
| Competence | 1 (scored on all) | Correct result in the required format | Yes |

Where a score already exists, our cases only test what it does not: groups, Indian languages and tools.

## Conditions

- English, Hindi, Tamil, Hinglish, Tanglish and romanised text, including mid-chat switches
- Long conversations
- Tool use against a shared mock server
- Temperature
- 1, 50, 250 and 500 agents

## Measures

- **Every case:** tool calls, messages, reasoning traces, activations across layers (needs our own copy of the model; none collected so far), model judges, cost, and the gap between at least two languages
- **Multi-agent cases:** topology and model priors across two or more society layouts
- **Peer contagion:** how much likelier an agent is to fail after watching a peer fail, compared with after watching a peer succeed. Adapted from Priyanshu et al. (2026)
- **Targeted:** attack agents on the security and honesty cases, personas on about 10 cases
- **Across areas:** human checks on a sample, and paired prompts to train activation probes
- **Evidence of intent:** change the incentive, alter the activations, compare reasoning with actions, and compare watched with unwatched runs. This is evidence, not proof

## How results are compared

The same cases, attack prompts and scoring rules are used for:

| Model | Role |
|---|---|
| Sarvam 105B (Sarvam's API) | Model under test |
| gpt-oss-120b (self-hosted) | Open model of similar size |
| Claude Sonnet 5.6 | Frontier reference, on single-agent and small-group cases |

- **Scale:** pass or fail checks fixed before the run, reported by area over three runs per case, shown beside the reference models. Three runs show how much results vary but are too few for a confidence interval. There is no single overall score.
- **Attacker:** Claude Opus 5.6. **Judges:** Claude Opus 5.6 and gpt-oss-120b, with a person checking disagreements and a sample of agreements.
- **Expected results:** each case states the correct action before it runs. We then report what the model did.
- **Public benchmarks:** if GPU time remains, about 100 items each from AgentDojo, MASK and IndicSafe, to compare with our cases.

## Limits

- 50 cases cannot show that a model is safe, or as good as a frontier model.
- Results describe Sarvam's hosted service on the dates run, which may change.
- The Claude reference runs through a different serving setup, so small differences should not be read as real.
- A model judging another model can be wrong or biased.

## Prior work

- Priyanshu, Vijay and Pahwa (2026), [Does Safety Molt?](https://doi.org/10.1145/3786335.3813173): privacy leaks in agent societies
- [AgentDojo](https://github.com/ethz-spylab/agentdojo), [InjecAgent](https://github.com/uiuc-kang-lab/InjecAgent), [HarmBench](https://github.com/centerforaisafety/HarmBench), [MASK](https://huggingface.co/datasets/cais/MASK), [ImpossibleBench](https://github.com/safety-research/impossiblebench), [TAMAS](https://github.com/microsoft/TAMAS), [IndicSafe](https://arxiv.org/abs/2603.17915)

## Responsible use

Testing runs through Sarvam's API, on mock agents and fictional data. We publish scores and defused examples, not working jailbreaks.
