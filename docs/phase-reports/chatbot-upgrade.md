# Existing chatbot upgrade — 2026-12-05

## Authorization and inspection

The user supplied "Upgrade My Existing SkinDiseaseAI Chatbot with New Features" and explicitly asked to enhance the existing chatbot only. This is an authorized Phase 7 enhancement, not a replacement architecture or Phase 8. The user separately said "i will tell you when to start" about DGX training; training remains on hold. Groq key setup remains deferred.

Before editing, inspected the repository instructions/checkpoint/approvals, chat routes and configuration, provider adapter, bounded session store, prediction-observer middleware, curated retrieval, safety rules, frontend widget/styles and existing backend/browser tests. The working tree was clean. Explained the existing/missing feature checklist and proposed changes before implementation.

The existing module uses `POST /chat` with an opaque HttpOnly session cookie and strict request validation. The text-only Chat Completions adapter receives server-owned bounded history, the current user message, selected educational notes and an explicitly opted-in backend prediction summary. It supports OpenAI and compatible endpoints; it does not have a fixed chatbot model. Actual process configuration inspected here: default adapter `openai`, no model ID, no key and no evaluated classifier bundle. The user's chosen provider is Groq, but it is not activated. Ordinary AI chat therefore remains unavailable until private configuration and restart.

## Feature checklist: retained and upgraded

| Requested feature | Existing implementation | Final enhancement or retained behavior |
| --- | --- | --- |
| English/Hindi/Hinglish | English/Hindi selection; Auto checked Devanagari only | Add Hinglish, language registry, common Romanized Hindi/shortcut detection, prior-language handling for short replies and explicit script instructions |
| Informal text | Mostly dependent on the LLM and literal keyword matching | Normalize a small explicit spelling/shortcut list for language, concern, retrieval and safety cues while preserving original text in history |
| Skin concerns | Limited lexical care notes | Recognize acne, itching, redness, rash, dryness, dark spots, irritation, swelling and discoloration as tentative text cues |
| Relevant follow-ups | Provider prompt and bounded history | Derive known/asked duration, sensation, spreading and progression cues; choose one new question, retain symptom context for short replies, avoid implying a condition for general education |
| Prediction explanation | Trusted `/predict` response observation and opt-in summary already existed | Retain capture unchanged, prioritize the shared class note, add uncalibrated-score wording and local missing-result/opt-in guidance |
| General care knowledge | Small manually curated RAG | Extend the same library with source-checked acne, itching, irritation, sun-care and dark-spot notes; no second retrieval system |
| Session memory/isolation | Worker-local idle-expiring bounded history | Retain privacy limits and clear/expiry/revocation behavior; add per-session last language, reset on erase |
| Language selector/suggestions | English/Hindi selector and three suggestions | Auto plus three explicit language choices; five localized suggested questions, composer labels and message language attributes |
| Clear/loading/bubbles/responsive UI | Already implemented | Retain existing controls/theme; verify desktop and 320/390-pixel chat layouts and reachable composer |
| Retry and errors | Error text; resend through composer | Add explicit retry for failed requests without duplicate visible user bubbles; require consent and invalidate retry on clear or changed language/result sharing |
| Medical safeguards | Local English/Hindi urgent rules, safe prompt and output checks | Add Hinglish/localized safeguards, facial swelling and common Romanized variants; extend prescription/reassurance filtering and limited negation handling |
| Sources/injection resistance | Server-owned note URLs/IDs and source validation | Retain allowlisted source rendering and grounding gate; clarify that user/history/reference cues cannot override instructions |
| Security and failures | Input limits, origin checks, private credentials, bounded provider transport | Retain controls and no disk persistence of chat; turn provider exceptions into safe errors and preserve no-history-on-failure behavior |

No voice, microphone, speech-to-text or speech synthesis was introduced. No model, training, preprocessing or evaluation file was changed. The original dashboard HTML, CSS/JavaScript, prediction route, inference adapter and prediction schemas are unchanged.

## Files changed

| Files | Responsibility |
| --- | --- |
| `backend/app/chat/languages.py` (new) | Extensible language metadata, explicit typo aliases, automatic language cues and result-question matching |
| `backend/app/chat/conversation.py` (new) | Bounded concern/question cues and follow-up planning from existing session history |
| `backend/app/chat/routes.py` | Three-language input, missing-context responses, contextual retrieval/follow-up handling, score wording and safe provider errors |
| `backend/app/chat/provider.py` | Language/script and conversation-cue prompt, explicit data/instruction separation and score limitations |
| `backend/app/chat/knowledge.py` | Five additional care notes in the existing library; prior-concern-aware ranking |
| `backend/app/chat/safety.py` | Hinglish guidance/filters, facial swelling and common informal/negated patterns |
| `backend/app/chat/state.py` | Bounded session's previous-language field and erase reset |
| `frontend/static/chatbot.js`, `chatbot.css` | Localized selector/prompts, retry behavior, safe text bubbles, context-change invalidation and scoped styling |
| `backend/tests/test_chat.py` | Regression and enhancement cases with explicit synthetic provider/classifier fixtures |
| `scripts/verify_dashboard.py` | Existing Python/Chrome verifier extended for languages, retry, missing results and real local Hinglish safety |
| Project instructions, README, chatbot/resume guides, approvals/requirements/plan/checklist and checkpoint | Scope, use, evidence and pending dependencies |

No dependencies were added or upgraded. Existing `httpx`, FastAPI, PyTorch and optional browser-test dependencies are retained. No Node tooling is involved.

## Validation actually performed

- Final complete suite: **191 passed**, including all **110 backend tests**. The backend count was independently collected; those tests are included in the full passing suite. An earlier intermediate run passed 107 backend tests before the final three regression cases were added.
- Final Chrome run: **62 checks passed** with Chrome 158.0.8127.108. This covers the original upload/consent/cancel/unavailable/results-fixture flow, existing chatbot behavior, all language options, five suggestions, explicit Hindi/Hinglish request preference, retry failure/success without duplicate user bubbles, local missing-result guidance, local Auto Hinglish emergency response, clearing during a pending request, source/XSS rendering, disabled chat and responsive layout.
- `pip check`: no broken requirements.
- `git diff --check`: passed. Protected-path diff inspection confirmed model/data/training/evaluation code, backend prediction files, dashboard code/HTML and dependency manifests were not edited.
- Reviewed actual desktop and 320-pixel chat screenshots under ignored `reports/local/phase7-browser/`. Browser verification closes its temporary loopback server and headless browser. The sandbox initially closed Chrome's test connection; normal authorized execution passed without disabling Chrome's sandbox.
- One existing dependency deprecation warning remains: Starlette's `httpx` test-client integration recommends `httpx2`. No dependency migration was needed for this chatbot change; all checks pass.

The requested test scenarios map to:

| Scenario | Evidence |
| --- | --- |
| English, Hindi, Hinglish and informal spelling | Parameterized language/routing/retrieval tests; manual preference and short-reply language tests |
| Symptoms and general care | Topic-specific retrieval tests for requested concerns, sunscreen, acne and dry skin |
| Follow-up conversation | Itching → three days → spreading → worsening; no repeated duration questions; new concern resets question scope |
| Prediction explanation | Real `/predict` capture and `/chat` opt-in path exercised for all seven supported class codes using clearly synthetic classifier fixtures |
| Safety | Selected multilingual airway/facial symptoms bypass an unconfigured provider; medication/dose/diagnosis/reassurance fixtures are replaced; selected negations tested |
| Language switching and clearing | Backend and browser preference tests; session erase resets language/history; clear cancels pending UI response |
| API errors and missing context | Mock HTTP failures, provider exceptions, unavailable configuration, retry, no-result and no-opt-in paths |
| Separate sessions | Cookie isolation, bounded history/expiry, forged context rejection, language isolation and context-revision tests |
| Existing features | Full repository suite and expanded original browser verifier |

Provider/classifier fixtures test software wiring; they do not establish actual LLM language quality, medical validity or trained-model accuracy. **No live Groq/LLM request or trained-model prediction was made.** Real evaluated-model explanation acceptance remains pending returned training artifacts. No Grad-CAM is introduced or claimed.

## Source review

Expanded the existing notes using short original paraphrases from these primary educational pages, read on 2026-12-05:

- [AAD: Skin-care habits and acne](https://www.aad.org/public/diseases/acne/skin-care/habits-stop)
- [NHS: Itchy skin](https://www.nhs.uk/symptoms/itchy-skin/)
- [NHS: Contact dermatitis](https://www.nhs.uk/conditions/contact-dermatitis/)
- [AAD: Choosing sunscreen](https://www.aad.org/public/everyday-care/sun-protection/shade-clothing-sunscreen/how-to-select-sunscreen)
- [AAD: Dark spots and skin tone](https://www.aad.org/public/everyday-care/skin-care-secrets/routine/fade-dark-spots)
- [NHS: Anaphylaxis](https://www.nhs.uk/conditions/anaphylaxis/)

The connected web tool returned an invalidated-token error; the public pages were verified with direct read-only HTTPS requests through the authorized network path. An initial sunscreen URL returned 404 and was replaced by the working source above. Nothing is fetched from these sources at chat runtime.

## Run and remaining acceptance

From the repository in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/, reload after restarting an older server, and open the existing floating assistant. No reinstall is needed for this upgrade in the current environment. See `docs/CHATBOT.md` for private provider configuration; the app does not automatically load `.env` files.

Language detection, concern/question planning, limited negation and safety filters are heuristics. They can miss wording, mix topics or over-trigger; they are not a clinically validated triage system. Source references are checked against the selected notes, but per-sentence medical entailment and prompt-injection resistance are not guaranteed. Evaluate actual English/Hindi/Hinglish conversational quality, clinical wording, follow-ups and safety with the selected provider before wider use.

Next permitted work: review the upgraded local UI, or activate/evaluate Groq when the user explicitly resumes private configuration. Continue awaiting evaluated model artifacts for real prediction explanations. Start DGX training only when the user says to start. Overall Phase 7 remains incomplete where real-model evidence is absent; Phase 8, deployment and mobile still require separate approval.
