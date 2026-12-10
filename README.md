# SOVRA

**Van beleid naar inkooptafel.** Team JSHICT / SOVRA ([jshict.nl](https://jshict.nl)), repository `onegov3-inkooptafel`.

**A buyer at a municipality or other government body answers a few questions about one purchase
and gets the digital-sovereignty requirements that fit that purchase: each with its public
source, each placed in the tender or on the buyer's own action list, and a reason for every
requirement that was left out.** Readable rules decide; no language model does. After a click, a
model may write a few typed words out as a description (adding no facts), suggest answers from the
buyer's own description and explain the outcome, but a suggestion only counts after the buyer
accepts it.

![Screenshot of the tool: questions on the left, the requirement set on the right](submissions/JSHICT/app/schermafdruk.png)

Built at OneGov Hackathon #3 (9–10 December 2026), challenge 2 "Van beleid naar inkooptafel".
Based on the starter [govtechnl/onegov3-inkooptafel](https://github.com/govtechnl/onegov3-inkooptafel).

Public repository: https://github.com/JSHICT/onegov3-inkooptafel · Alkemio: <link follows>

## Judging criterion → where the evidence is

Per criterion in [docs/judging-criteria.md](docs/judging-criteria.md), where to check it. Where something is not shown, it says so.

| # | Criterion | Where the evidence is |
|---|---|---|
| M1 | Working tool, focused set from SEAL level and scope | [*Worked cases*](#worked-cases): BAG and GGD both at SEAL-3, sets differ by seven requirements; test `test_bag_en_ggd_op_seal3_verschillen_precies_op_zeven_eisen` in [`tests/test_motor.py`](submissions/JSHICT/tests/test_motor.py); all eight outcomes in [`uitkomsten/`](submissions/JSHICT/uitkomsten/LEESMIJ.md). Live demo and recording: 10 December |
| M2 | Every selected requirement traceable to a public source | A source per requirement in every outcome ([`uitkomsten/`](submissions/JSHICT/uitkomsten/LEESMIJ.md)); test `test_elke_eis_heeft_een_bekende_bron` in [`tests/test_motor.py`](submissions/JSHICT/tests/test_motor.py) |
| M3 | A reason for every requirement left out | The list "weggelaten" on the screen and in the export, always with a reason; test `test_elke_weggelaten_eis_heeft_een_nederlandse_reden` in [`tests/test_motor.py`](submissions/JSHICT/tests/test_motor.py) |
| M4 | Selection rules explicit, no decision in a prompt | [*Where the rules live*](#where-the-rules-live); tests `test_een_regel_aanpassen_verandert_de_uitkomst` ([`test_motor.py`](submissions/JSHICT/tests/test_motor.py)), `test_uitleg_verandert_de_uitkomst_nooit` ([`test_uitleg.py`](submissions/JSHICT/tests/test_uitleg.py)), `test_een_voorstel_verandert_de_uitkomst_niet` ([`test_voorstel.py`](submissions/JSHICT/tests/test_voorstel.py)) |
| M5 | Code and rules open, public repo linked in Alkemio | [*Licence*](#licence): code Apache-2.0, rules CC BY 4.0. **One exception:** [`ibd-kritieke-processen.yaml`](submissions/JSHICT/regels/ibd-kritieke-processen.yaml) is CC BY-NC-SA 4.0, because its source requires that. Public repository: see above; Alkemio link follows on 10 December |
| S1 | Works for different kinds of procurement | Eight purchases in [`cases/`](submissions/JSHICT/cases/), built on the starter cases (BAG in two variants, GGD, reseller) plus four mixes of our own (one after the HenT hosting case); `python -m motor --alle` |
| S2 | Usable by non-technical users in about five minutes | **Not measured yet: to be measured on 10 December.** Plain Dutch on the screen, "Dit betekent voor u" for every requirement, "weet ik niet" as a real answer; one conversation with a buyer, not a test |
| S3 | Coverage against the DACC library | **Not possible for us:** the DACC library is not shared with teams ([docs/requirements.md](docs/requirements.md)) |
| S4 | Aligned with frameworks and the floor from law | [`kruisverwijzing.yaml`](submissions/JSHICT/regels/kruisverwijzing.yaml) (GIBIT, VNG, EU CSF) and [`tests/test_kruisverwijzing.py`](submissions/JSHICT/tests/test_kruisverwijzing.py); law: 16 Cbw requirements and our AVG requirement never drop out by scope (`test_wettelijke_eisen_vallen_nooit_weg_door_de_scope`) |
| S5 | Library and rules separate from the interface | Rules in [`regels/`](submissions/JSHICT/regels/), the screen only calls the engine; `test_een_regel_aanpassen_verandert_de_uitkomst`; the stored outcomes in `uitkomsten/` show what changed ([`tests/test_uitkomsten.py`](submissions/JSHICT/tests/test_uitkomsten.py)) |
| X1 | A language model decides level, classification or selection | Avoided: see M4 and [*GreenPT*](#greenpt). A suggestion counts only after the buyer accepts it; measurement in [`metingen/`](submissions/JSHICT/metingen/LEESMIJ.md) |
| X2 | Requirements that exclude suppliers without justification | Partly addressed: every requirement in the tender has a source and a reason, and scope removes what does not fit. Not reviewed by a procurement lawyer |
| X3 | Showing every requirement for a level | Avoided: the BAG gets 38 requirements in the tender instead of 72 ([*Worked cases*](#worked-cases)) |
| X4 | Autonomy washing | Unknown answers go to "controleren", not to the tender; a lower level needs a reason. Supplier claims: "yes" only counts with evidence ([`vergelijken.yaml`](submissions/JSHICT/regels/vergelijken.yaml)) |
| X5 | Non-reproducible or closed | 540 tests; outcomes regenerate identically ([`tests/test_uitkomsten.py`](submissions/JSHICT/tests/test_uitkomsten.py)); the suggestion measurement with every suggestion in [`metingen/voorstellen-meting.json`](submissions/JSHICT/metingen/voorstellen-meting.json). The calls to GreenPT themselves need a key |
| C1 | Open-source viability | Not done |
| C2 | Link to the DACC maturity model | Not done |
| C3 | Usable by several organisations at once | Not done |
| C4 | Toets to DACC matrix (K1-K4 × D1-D4) | Own proposal, informative: [`dacc.yaml`](submissions/JSHICT/regels/dacc.yaml); test `test_geen_invloed_op_niveau_en_selectie` in [`tests/test_dacc.py`](submissions/JSHICT/tests/test_dacc.py) |
| C5 | Link to landing zones | Not done |
| C6 | Record once, account many times | Not done |

## What it does

1. The buyer describes the purchase and answers seven questions from the "classificatietoets" (three on how critical the process is, two on availability, two on confidentiality) and seven yes/no/don't-know questions about the service.
2. The engine derives an SVB profile and an indicative SEAL level. The buyer may choose another level, only with a reason; a lower level also gets a warning to have the choice checked by the CISO and the privacy officer (FG), on the screen and in the export.
3. Every requirement in the library ends up in exactly one list: "bestek" (ask the supplier), "actielijst" (arrange it yourself), "controleren" (stays until an unknown answer is known) or "weggelaten" (left out, always with a reason).
4. Every requirement carries its public source and a trace of plain Dutch sentences explaining why it is where it is. Every requirement in the library (all 114, including our own GDPR requirement) also gets one plain sentence, "Dit betekent voor u" (what it means for you in practice); for the 16 requirements from the Dutch Cybersecurity Act (Cbw) that sentence starts with "Wettelijke ondergrens als uw organisatie onder de Cyberbeveiligingswet valt" (a legal floor if your organisation falls under that act). From [`eisen-in-gewone-taal.yaml`](submissions/JSHICT/regels/eisen-in-gewone-taal.yaml).
5. No decision is made by a language model. Optionally, and each time only after a click, a model (DeepSeek via GreenPT) can write a few typed words out as a purchase description without adding facts ("Uitschrijven": what is missing becomes an open question in [brackets]), suggest answers from the buyer's own description, each with a literal quote (the buyer accepts or changes each one, and the screen shows the energy and CO₂ of the call), and afterwards explain the result.
6. Next to the level, every outcome carries a DACC indication (criticality K1-K4 × data classification D1-D4 → SEAL), or says it cannot be determined when the toets answers are unknown. This is **our own proposal, informative only**: it never changes the level or the selection, and it is not the official DACC matrix (see *Status*).
7. From the requirements in the tender, the tool makes a questionnaire for suppliers (pdf, and a CSV file to fill in). Each supplier answers per requirement: complies (yes, partly, no), an explanation and the evidence. The buyer uploads the answers and sees the suppliers side by side, or only the differences. **No final score and no ranking:** the tool counts according to fixed rules in a rules file ([`vergelijken.yaml`](submissions/JSHICT/regels/vergelijken.yaml)): "yes" only counts as demonstrated with evidence, and a legal requirement that is not demonstrated gets a separate warning. The buyer weighs. No language model is involved.

## Run it

Requirements: Python 3.13 (the starter tooling asks for 3.10 or newer; we only tested 3.13),
`pyyaml` and `jsonschema` (the same two the
starter tooling needs), and `pytest` for the tests. No other packages; the server uses the Python
standard library.

```bash
pip install pyyaml jsonschema pytest
cd submissions/JSHICT

python app/server.py                        # the screen: http://127.0.0.1:8000/  (--port 8010 if 8000 is taken)
python -m motor cases/ggd-forensisch.yaml --json   # one purchase, full outcome as JSON
python -m motor --alle                      # all eight purchases as one table
python -m pytest tests                      # the tests
```

The server listens on 127.0.0.1 only and needs no internet; only the optional write-out ("Uitschrijven"),
suggestions and explanation call GreenPT, each only after a click and with a key. More detail: [submissions/JSHICT/app/LEESMIJ.md](submissions/JSHICT/app/LEESMIJ.md).

Node.js is only needed to regenerate the outcome documents in `uitkomsten/` (they are committed,
so you can read them without it).

**Language.** This README is in English. All output for buyers is in Dutch, as
[CONTRIBUTING.md](CONTRIBUTING.md) allows ("Output for buyers … may be in Dutch, because that is
what goes into Dutch tenders"). The folder guides (`LEESMIJ.md`) and the comments in the rules are
in Dutch on purpose as well: they are written for the same buyers and information managers, who
are meant to read and change the rules without a programmer.

## Where the rules live

**No decision is in a prompt or made by a language model (M4).** Every choice the engine makes
comes from these files in [submissions/JSHICT/regels/](submissions/JSHICT/regels/); the code in
`motor/` only reads them. Explained for non-programmers in [regels/LEESMIJ.md](submissions/JSHICT/regels/LEESMIJ.md).

- [`vlaggen.yaml`](submissions/JSHICT/regels/vlaggen.yaml): the scope vocabulary, the questions about the service, and when a follow-up question appears.
- [`voorwaarden.yaml`](submissions/JSHICT/regels/voorwaarden.yaml): per requirement the condition (`applies_when`), the reason when it drops out, who arranges it, and the quote it rests on.
- [`extra-eisen.yaml`](submissions/JSHICT/regels/extra-eisen.yaml): one requirement of our own from law (AVG article 28, processor agreement), with its condition.
- [`niveau.yaml`](submissions/JSHICT/regels/niveau.yaml): from the classification to SVB profile A/B/C and indicative SEAL-2/3/4, each rule with its quote.
- [`kruisverwijzing.yaml`](submissions/JSHICT/regels/kruisverwijzing.yaml): for 23 of our worked-out requirements, where they also appear in GIBIT 2025 or the VNG cloud guidance (PvE annex), with article or PvE ID, a verbatim quote and whether it covers the requirement fully or partly; plus, for 14 requirements, the SOV objective of the EU Cloud Sovereignty Framework where the SVB label names one (S4); shown in the outcome, never used for the selection.
- [`ai.yaml`](submissions/JSHICT/regels/ai.yaml) and [`prompts/`](submissions/JSHICT/regels/prompts/): settings (one block each for `uitleg`, `voorstel` and `uitschrijven`, plus the prices per model) and the three prompts for the model calls only; they cannot change the selection.

The requirement texts and sources come unchanged from the starter: `data/svb-maatregelen.yaml`,
`data/sources.yaml`, `data/toets.yaml` and the schemas in `data/schemas/`. Step 1, the
classification, uses the starter's `tooling/inkooptafel/toets.py` without changes.

**Critical processes of municipalities (IBD).** Feedback at the hackathon: the IBD's list of
critical municipal processes matters for the level. [`ibd-kritieke-processen.yaml`](submissions/JSHICT/regels/ibd-kritieke-processen.yaml)
holds the 17 critical processes from the IBD's "Lijst kritieke processen gemeente BIO2" (version
1.1), with domain, process and the IBD's scores for B, I, V, RPO and RTO (1-5, each with a short
text); not the column with information systems and not the "overige processen". The screen asks
which process the purchase belongs to, before the questions on criticality. Choosing one **does
not change the level**; the screen then says that the IBD calls the process critical and asks the
buyer to check with the CISO whether the municipality formally designated it. Only the buyer's own
answer to "Is het proces formeel aangewezen als kritiek?" counts, through `formeel_kritiek` in the
starter's toets; it is never suggested by the model. The question on outage shows the IBD's
recovery time as a hint, not as an answer. Note that in the starter's toets the process owner's
judgement (`oordeel`) wins over `formeel_kritiek`; the screen says so at that question. Attribution
as the source asks: "Vereniging van Nederlandse Gemeenten / Informatiebeveiligingsdienst voor
gemeenten", licence CC BY-NC-SA 4.0. **That file is therefore under CC BY-NC-SA 4.0**, not CC BY
4.0 like our other rules (see *Licence*). The spreadsheet itself is not in the repository.

Tests: [submissions/JSHICT/tests/](submissions/JSHICT/tests/), run with `python -m pytest tests`
from `submissions/JSHICT`: 540 tests. They check among other things that every requirement is in
exactly one list, that every left-out requirement has a reason, that the same input gives the same
output, and that the outcome never changes through the explanation.

## Worked cases

The eight purchases are in [submissions/JSHICT/cases/](submissions/JSHICT/cases/); their outcomes,
as Markdown and JSON, with a summary table, are in
[submissions/JSHICT/uitkomsten/LEESMIJ.md](submissions/JSHICT/uitkomsten/LEESMIJ.md).

M1, two cases of different scope: the BAG application of Purmerend (`bag-purmerend-seal3`) and
the forensic application of the GGD (`ggd-forensisch`) both come out at SEAL-3, so the level does
not separate them. Their scope does:

| Purchase | Level | "Bestek" | "Actielijst" | "Controleren" | Left out by level | Left out by scope |
|---|---|---:|---:|---:|---:|---:|
| BAG application | SEAL-3 | 38 | 21 | 2 | 41 | 12 |
| Forensic application (GGD) | SEAL-3 | 37 | 19 | 10 | 41 | 7 |

Seven requirements stay in for the GGD but not for the BAG (SVB-B-DS-02, B-DS-06, B-DS-09,
B-OS-01, B-OS-21, B-TS-06, B-TS-12); none goes the other way. For the BAG, five of them are left
out, each with its reason. The other two (B-DS-02 and B-OS-01) go to "controleren": what would let
them drop out for the BAG is not in the requirement text but in the source behind it (the ABRO
says the measure is not needed for every service), so the tool does not drop them on its own and
asks the buyer to check (`bij_twijfel` in `voorwaarden.yaml`). Numbers from
`python -m motor --alle`; a test (`tests/test_motor.py`) checks the seven and the two.

## GreenPT

Used for three things, all optional and each only after a click: writing a few typed words out as
a purchase description (Uitschrijven, below), suggesting answers to the questions from the buyer's
own description (AI-plek A, below), and a plain-language explanation of the outcome (AI-plek B). Not
for the SEAL level, not for the classification, not for the selection. Tested with real calls on
9 December 2026, in four rounds: all eight worked purchases with two models, then three more
rounds with the chosen model only (56 calls, 3 to 15 seconds each, under one euro cent per
explanation). In the first round the models named a wrong count for the "bestek" list in half of
the explanations; after the fixes below, every count was right. Each round found something that
is now covered by the check or the prompt (see the check below). The automated tests use a fake model
and never go over the network.

- Model (pinned name and version): `deepseek-v4.1-flash-1017`, the 17 October 2026 snapshot of
  DeepSeek V4.1 Flash on GreenPT, temperature 0.1, max 2000 tokens, wait at most 20 seconds
  (then the screen says "GreenPT niet bereikbaar" and the requirement set stays complete), thinking switched off
  (`reasoning_effort: "none"`) and JSON output (`response_format: json_object`). Without
  switching thinking off, both models we tried spent all their tokens on thinking and gave no answer;
  the screen then says "Het model liep uit zijn ruimte". Pinned in
  [`submissions/JSHICT/regels/ai.yaml`](submissions/JSHICT/regels/ai.yaml). Chosen because it is
  the only chat model that GreenPT recommends with a fixed snapshot date in its name, so the
  explanation is repeatable. The catalogue has other dated models
  (`mistral-small-3.2-24b-instruct-2506`, `qwen3-235b-a22b-instruct-2507`,
  `deepseek-v4-flash-0731`), but GreenPT marks those "Not recommended"
  ([docs.greenpt.ai/model-cards](https://docs.greenpt.ai/model-cards)). DeepSeek is a Chinese
  model family; here it runs on GreenPT's infrastructure, it only explains, and switching
  models is one line in `ai.yaml`.
- Where it runs: GreenPT's European endpoint. GreenPT states that "Prompts are processed in the
  EU and are not used to train models" ([greenpt.com/api](https://greenpt.com/api)).
- Called from: `roep_aan()` in
  [`submissions/JSHICT/motor/uitleg/greenpt.py`](submissions/JSHICT/motor/uitleg/greenpt.py)
  (standard-library `urllib`, `POST https://api.greenpt.ai/v1/chat/completions`), only via three
  functions, each only after a click on the screen (endpoints in `submissions/JSHICT/app/server.py`):
  `leg_uit()` in `motor/uitleg/uitleg.py` after "Leg uit in gewone taal" (`POST /api/uitleg`);
  `stel_voor()` in `motor/voorstel/voorstel.py` after "Versturen naar GreenPT" (`POST /api/voorstel`);
  `schrijf_uit()` in `motor/uitschrijven.py` after "Schrijf uit" (`POST /api/uitschrijven`).
- Prompts: [`submissions/JSHICT/regels/prompts/`](submissions/JSHICT/regels/prompts/) (`uitleg.md` for the explanation, `voorstel.md` for the suggested answers, `uitschrijven.md` for writing out the description).
- Prompts and responses logged in: `submissions/JSHICT/logboek/greenpt-YYYYMMDD.jsonl`, one JSON
  line per call with time, model, settings, prompt hash, the input sent, the raw answer, why the
  model stopped (`finish_reason`), the tokens used and the result of the check; never the key.
  These files stay local (`.gitignore`); `logboek/VOORBEELD.jsonl` is one real, approved call
  (9 December 2026, the office-suite purchase).
- What is sent for the explanation (plek B): only the SEAL level with its origin, the counters (under names that cannot be
  misread: `bestek`, not `eisen`, plus a ready-made `totaal_in_de_set`, so the model never has
  to add or subtract), and per requirement its ID,
  title, list (bestek, actielijst, controleren, weggelaten) and reason or trace. Not sent: the
  free-text "wat ga je aanschaffen", the organisation, the name of the purchase or case, the
  questionnaire answers, the user's own reason for a level, or full requirement texts. One
  function decides this: `schone_invoer()` in `motor/uitleg/invoer.py`, also used by the tests.
- Check after the call (plain code, no AI): strict JSON, every paragraph names at least one ID,
  every named ID exists in the outcome, and every number is one of the counters that were sent
  (numbers inside requirement IDs, "SEAL-3" or a requirement title such as "artikel 28" are
  allowed); "geen" or "niets" next to a list is only accepted when that list is empty. If the
  check fails, the answer is discarded and the screen
  says "De uitleg kwam niet door de controle" with the reason. The selection never changes.

The key is read from the environment or from `submissions/JSHICT/.env` (`GREENPT_API_KEY`),
which is ignored by git. Without a key the tool works fully and shows "Geen GreenPT-sleutel
ingesteld". For a demo without a key, start the server with `INKOOPTAFEL_NEPMODEL=1`: the screen
then says clearly that the written-out text, the explanation and the suggestions come from a fake model.

### AI-plek A: voorstellen (suggested answers)

The buyer may describe in their own words what they are buying. A model reads that text and
suggests answers to the questions it really answers, each with a short reason and a **literal
quote** from the text. **The buyer decides**: the screen sends a suggestion to the engine only
when the buyer accepts it; until then nothing changes. Questions the text says nothing about get
no suggestion ("rather nothing than a guess").

- Endpoint: `POST /api/voorstel` with `{"omschrijving", "al_beantwoord"}` in
  `submissions/JSHICT/app/server.py`; code in
  [`submissions/JSHICT/motor/voorstel/`](submissions/JSHICT/motor/voorstel/), prompt
  `regels/prompts/voorstel.md`, settings in the `voorstel` block of `regels/ai.yaml` (same pinned
  DeepSeek model, temperature 0, thinking off, JSON, wait at most 20 seconds).
- What is sent: only the description the buyer typed (at most 2000 characters) and the questions
  on the screen that are still open ("weet ik niet" counts as open), with their allowed answers
  "ja" or "nee": V3 and V5 of the classificatietoets and the questions about the service. Not
  sent: questions already answered and their answers, the three questions about how critical the
  process is (the buyer always answers those), the organisation, the requirements. The screen
  says this before the click; `GET /api/voorstel` also gives the list of questions, the same list
  the check uses (`motor/voorstel/vragen.py`), so screen and back end stay in step.
- Check (plain code): only known question IDs, only "ja" or "nee", the quote must appear
  literally in the description (whitespace aside), no suggestion for a question already answered
  or not shown. A suggestion that fails is dropped with its reason; if all fail, nothing is shown.
- Logged locally only (not in git): in `logboek/voorstel-YYYYMMDD.jsonl` and in the SQLite database
  `logboek/inkooptafel.sqlite` (`motor/database.py`), including the description and what the buyer
  did with each suggestion (accepted, changed or ignored). The cost of each call is computed from the
  prices per model in `regels/ai.yaml`; GreenPT does not send a price.
- Impact: GreenPT returns an `impact` block with every answer. We convert it to Wh and grams of
  CO₂ and show it with the suggestions. Measured on the eight worked purchases (9 December 2026; every suggestion, quote and impact in
  [`metingen/voorstellen-meting.json`](submissions/JSHICT/metingen/voorstellen-meting.json)):
  the model suggested 18 answers from the one-line purchase description, 17 equal to the answers
  in our worked purchase (answers we wrote ourselves, not those of a real buyer); for the other 54 questions it said nothing. One was wrong ("no" because something
  was not mentioned), which is why the buyer decides. All 8 calls together: 0.41 Wh, 0.033 g CO₂,
  under one euro cent. In an earlier run `glm-5.3` was as accurate but used about five times the
  energy, and the check dropped three of its suggestions.

**Uitschrijven** (write it out): a button at question 1 turns a few typed words into a purchase
description as a municipal buyer writes it, via the same GreenPT model (`POST /api/uitschrijven`,
[`motor/uitschrijven.py`](submissions/JSHICT/motor/uitschrijven.py)). It adds no facts: what is
missing becomes an open question in [square brackets], the server refuses an outcome that names
AI, medical data, cloud, a link to other systems and the like when the buyer did not, and a quote
from inside brackets never counts as evidence for a suggested answer; the text only goes into
question 1 when the buyer clicks "Gebruik deze tekst".

- What is sent: only the words the buyer typed in the Uitschrijven field (at most 1000 characters),
  after a click on "Schrijf uit". Not sent: the answers, the organisation, the requirements
  (`berichten_voor()` in `motor/uitschrijven.py`). Without a key nothing is sent: a fixed template (the fake
  model, labelled as such) puts the typed words in a sentence with the open questions.
- Settings in the `uitschrijven` block of `regels/ai.yaml` (same pinned DeepSeek model, temperature 0,
  thinking off, JSON, at most 180 words back, wait at most 20 seconds); prompt
  `regels/prompts/uitschrijven.md`. Logged locally only, in `logboek/uitschrijven-YYYYMMDD.jsonl`.

## Status at submission (10 December 2026)

| Done | Not done |
|---|---|
| Rules engine ("motor") from questionnaire answers and scope to a focused requirement set, with a source per requirement and a reason per left-out requirement | Only 48 of the 113 SVB requirements have been assessed on scope; 24 of those got a condition (see *Assumptions*) |
| Eight worked purchases in `cases/`, with their outcomes written out in `uitkomsten/` | The check after a GreenPT call tests that every number is one of the counters, not that it is named with the right list |
| Local web screen: questions, the set grouped per dimension with "Dit betekent voor u" for every requirement, compare two purchases, export to Markdown or print | Questions per requirement (place C in our design) are not built |
| Plain-language explanation via GreenPT, checked by plain code (requirement IDs, numbers, "geen"); tested in four rounds of real calls; works without a key. Suggested answers from the buyer's own description (AI-plek A), each with a literal quote, accepted by the buyer; on the screen: the buyer confirms what is sent, then accepts each suggestion; energy and CO₂ of the call on hover. Measured on the eight purchases: 17 of 18 suggestions equal to the answer in our worked purchase, 1 wrong, 54 questions without a suggestion | The AVG article 28 quote is checked against a second source, not yet against EUR-Lex itself |
| C4, translation to the DACC matrix: **own proposal, informative.** Every outcome has a field `dacc` with criticality K1-K4, data classification D1-D4 and a SEAL level from our own matrix ([`regels/dacc.yaml`](submissions/JSHICT/regels/dacc.yaml)); it never changes the level or the selection, and it says so in plain words when it differs from the level from the SVB profiles | The real DACC definitions of K1-K4 and D1-D4 and the DACC matrix: not available to teams, so ours are not aligned with the DACC. The mentor said teams must devise them; the challenge text itself says the matrix comes from the DACC, which is why ours only informs. Shown small next to the level on the screen ("DACC-indicatie: K2 · D2 → SEAL-2", marked "eigen voorstel") and in the export |
| Supplier questionnaire and comparison: questionnaire from the tender requirements, upload of the filled-in files, a count per supplier by fixed rules and a view of only the differences; no score, no ranking. Shown with two invented suppliers (`tools/demo_vergelijken.py`) | Suppliers answer in our CSV file only; a free-form offer (pdf) cannot be read yet. Not tried with real suppliers |
| Choosing a lower level than the toets: only with a reason, and with a warning (record who decided, have it checked by the CISO and the FG) on the screen and in the export | Not tested with a real CISO or FG |
| 540 tests (36 for writing out the description at question 1, 7 for which question opens next, 20 for the IBD list of critical processes, 13 for the three demo purchases, 15 for the fake model used without a key, 192 for the engine, server and explanation, 12 for choosing a lower level than the toets, 23 for the local log database, 16 that keep technical names out of sentences for the buyer, 20 for the Cybersecurity Act sentences, 20 for the supplier questionnaire and comparison, 45 for the suggested answers, 61 for the DACC indication, 21 for the written-out outcomes, 39 for the links to GIBIT and the VNG cloud guidance) | |

## Assumptions and limitations

- SVB measures are concept material, not adopted policy. The tool says so in every outcome
  ("Advies, geen juridische conclusie").
- Of the 113 SVB requirements, 48 have been assessed on scope: all 28 of profile A and 20 of
  profile B. Of those 48, 24 got a scope condition (4 of A, 20 of B). The other 24 of profile A
  apply always, on purpose: the SVB says the BIO2 baseline keeps applying in higher profiles.
  The remaining 24 of profile B and all 41 of profile C stay in on their level alone; the
  outcome marks them "nog niet op scope beoordeeld" rather than dropping them silently
  ([`voorwaarden.yaml`](submissions/JSHICT/regels/voorwaarden.yaml)).
- "B-score 4 or higher gives profile B" is our own translation of the SVB's "Hogere
  continuïteitseisen"; the SVB gives no number. Written out with its quote in
  [`niveau.yaml`](submissions/JSHICT/regels/niveau.yaml).
- The quote of AVG article 28(3) in [`extra-eisen.yaml`](submissions/JSHICT/regels/extra-eisen.yaml)
  (the full first sentence) was checked word for word on 9 December 2026 against a second source,
  [privacy-regulation.eu/nl/28.htm](https://www.privacy-regulation.eu/nl/28.htm). EUR-Lex itself
  (CELEX 32016R0679) gave no text to an automated request, so it was not checked there.
- The GGD case ([`cases/ggd-forensisch.yaml`](submissions/JSHICT/cases/ggd-forensisch.yaml)) is
  short. What it does not say is set to "don't know" (cloud, process criticality) and some
  answers are assumptions (no AI, no chain links, no board decision), marked per line in the file.
  The BAG case has the same kind of marked assumptions.

## Licence

Code: Apache-2.0 ([LICENSE](LICENSE)). Rules, data and docs: CC BY 4.0
([LICENSE-DATA](LICENSE-DATA)). Both licence files come unchanged from the starter, and they
cover our own work too: our code in `submissions/JSHICT` (engine, server, screen, tests) is
Apache-2.0; our rules (`regels/`), cases and outcomes are CC BY 4.0.

Exception: material in `resources/svb/` and the measure texts in `data/svb-maatregelen.yaml`
come from the SVB and are not automatically covered by these licences (see
[resources/svb/README.md](resources/svb/README.md), "Use and licence").

Second exception: [`regels/ibd-kritieke-processen.yaml`](submissions/JSHICT/regels/ibd-kritieke-processen.yaml)
is adapted from the IBD's list of critical processes and is under CC BY-NC-SA 4.0, as its source
requires ("Vereniging van Nederlandse Gemeenten / Informatiebeveiligingsdienst voor gemeenten").

Third exception: the name SOVRA and the SOVRA logo are not covered by Apache-2.0 or CC BY 4.0.
All rights reserved. This covers the files in
[`app/static/merk/`](submissions/JSHICT/app/static/merk/) (see its
[LEESMIJ](submissions/JSHICT/app/static/merk/LEESMIJ.md)). If you reuse or adapt the tool, replace
the name and those files with your own.

`submissions/JSHICT/app/vendor/` contains NL Design System CSS under EUPL-1.2, copied unchanged
with its licence files (see [app/vendor/HERKOMST.md](submissions/JSHICT/app/vendor/HERKOMST.md)).

## Team

Team JSHICT / SOVRA, a solo entry.
