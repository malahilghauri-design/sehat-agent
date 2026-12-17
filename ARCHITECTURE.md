# SehatAgent architecture

## Architecture

![Architecture](architecture.svg)

## Overview

SehatAgent is a Flask web app with four agent modules and four JSON data
files. There are no API keys, no external model calls and no network
dependency at run time. Everything runs locally and offline.

```
User message
    |
    v
Flask app (app.py)
    |
    v
Coordinator Agent (agents/coordinator.py)
    |
    +-- medicine name(s) --> Medicine Agent (agents/medicine.py)
    |                          data/drugs.json, data/interactions.json
    |
    +-- symptoms ---------> Triage Agent (agents/triage.py)
    |                          data/triage_cases.json
    |
    +-- anything else ----> Education Agent (agents/education.py)
                               data/knowledge_base.json
    |
    v
Reply + agent name + escalation flag
```

## Request flow

1. The user writes a message in the chat page (`templates/index.html`) and
   picks an age group and symptom duration.
2. The browser posts JSON to `/chat`.
3. The Coordinator routes the message:
   - Two medicine names in the message: interaction check.
   - One medicine name: drug lookup.
   - A known symptom: triage scoring.
   - Anything else: education retrieval.
4. The reply is shown with the agent that answered. If the result is urgent,
   a high severity interaction, or no education answer was found, the
   coordinator sets `escalate: true` and the page shows an escalation box.

## Tools each agent can use

| Agent | Tools | Data |
| --- | --- | --- |
| Triage | `triage(symptoms, age_group, duration_days)`, `list_symptoms()`, `load_cases()` | `data/triage_cases.json` |
| Medicine | `lookup(name)`, `list_drug_names()`, `check_interaction(a, b)` | `data/drugs.json`, `data/interactions.json` |
| Education | `answer(question, lang)`, `list_topics()` | `data/knowledge_base.json` |
| Coordinator | `handle(message, age_group, duration_days)`, `state()` | none, uses the other three agents |

## Triage decision rules

The rules are fixed and listed in `agents/triage.py`, in order:

1. Any red-flag symptom means urgent.
2. Two or more severe symptoms mean urgent.
3. One severe symptom in a child or elderly patient, or with a fever,
   means urgent.
4. A total score of 8 or more means urgent.
5. Any moderate or severe symptom means see a doctor soon.
6. Symptoms lasting 7 days or more mean see a doctor soon.
7. A total score of 5 or more means see a doctor soon.
8. Otherwise self-care.

Weights: mild symptoms 1, moderate 2, severe 3, red flag 10. Duration of
7 days or more adds 2. Child or elderly age adds 1. The result always
returns the score and the reasons, so the decision is explainable.

## Education retrieval

Keyword scoring with inverse document frequency over the knowledge base
entries, plus a small bonus for an exact keyword phrase match. Common
words are removed with a stopword list. A minimum score of 1.5 is required;
below that the agent refuses instead of guessing. The answer always carries
its source entry.

## Conversation state

The Coordinator keeps an in-memory history of turns, the last agent used,
the last urgency, and whether escalation happened. State is per server
process and is not saved to disk. No user data is stored.

## Deployment

The app binds `0.0.0.0` and honours the `PORT` environment variable, so it
runs on Railway, Render or any container host. The Dockerfile uses
python:3.11-slim and installs only Flask. CI runs pytest and evaluate.py on
every push to main.

## Limitations

- The triage rules were written from first-aid guidance and the labelled
  dataset follows the same rules, so evaluation measures rule consistency,
  not clinical accuracy on real patients.
- The drug database and the knowledge base are small and curated by hand.
  They do not cover every medicine or topic.
- The app has no user accounts, no persistence and no doctor handoff
  channel. Escalation is a message on screen, not a real referral.

## Documentation pass 17 Dec 2026
48 authored cases shipped 48/48, held-out 12/12.
