# AI Receptionist & Cloud IVR Latency Benchmarks + Call-Overflow ROI Calculator

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-3776AB.svg)](./roi_and_latency_calculator.py)
[![Sub-500ms Voice Architecture](https://img.shields.io/badge/Target_Latency-%3C500ms_P50-2ea44f.svg)](./blueprints/cloud-ivr-simring-overflow.json)

Open-source **missed-call revenue-leakage calculator**, **SIP/WebRTC conversational voice latency budget analyzer**, and **multi-extension Cloud IVR + Simultaneous Ring (`SimRing`) routing blueprint** for SMBs, dental/medical clinics, law firms, home-service dispatch teams, and multi-location enterprises.

Engineered and maintained by **[SYNTHFY LLC](https://synthfy.us)** — creators of the **[Synthfy AI Receptionist & Softphone Platform](https://app.synthfy.us)**, **[MyBizNumber Virtual Business Phone & 10DLC SMS](https://mybiznumber.com)**, and **[Synthfy ERP](https://synthfyerp.com)**.

---

## 1. The Telephony Latency Problem: Why Legacy Voice Bots Feel Robotic

Human phone conversation relies on turn-taking gaps of **`200–500 ms`**. Traditional cascaded IVR bots chain four separate network hops (`PSTN/SIP -> Batch STT -> Text LLM -> REST TTS -> RTP`), routinely landing between **`1,800 ms` and `3,200 ms`** — causing callers to talk over the bot (`barge-in collision`) or hang up.

### End-to-End Voice Turn-Taking Latency Budget (`<500 ms` Streaming Audio Target)

| Pipeline Stage | Native Streaming Audio (`<500 ms` Target) | Legacy Cascaded `STT -> LLM -> TTS` | Engineering Notes |
| :--- | :---: | :---: | :--- |
| **1. PSTN / SIP RTP Ingress** | `35–55 ms` | `50–90 ms` | Regional media edge (`G.711 μ-law 8kHz` / `Opus 48kHz` WebRTC) with zero hair-pinning |
| **2. Voice Activity Detection (`VAD`)** | `120–160 ms` | `250–400 ms` | Semantic turn-end detection with instant barge-in audio buffer flush |
| **3. Speech-to-Text (`STT`) Hop** | `0 ms` *(fused)* | `350–650 ms` | Eliminated when streaming audio frames directly into a multimodal voice model |
| **4. First Audio Frame Inference (`TTFT`)** | `170–220 ms` | `450–900 ms` | Warm session state + pre-loaded business/FAQ/calendar tool schema |
| **5. Text-to-Speech (`TTS`) Synthesis** | `0 ms` *(fused)* | `350–600 ms` | Eliminated in native speech-to-speech generation |
| **6. Packetization & Jitter Buffer** | `40–65 ms` | `70–120 ms` | `20 ms` RTP frame pacing (`160-byte` G.711 payloads) |
| **Total Turn-Around (`P50`)** | **`~435 ms`** | **`1,810–2,760 ms`** | **`<0.5s` feels like a live human receptionist at the front desk** |

---

## 2. Hybrid `SimRing` + Multi-Extension Cloud IVR + AI Overflow Blueprint

Most real-world businesses do **not** want every daytime call forced through a rigid menu tree—nor do they want a single busy phone line sending high-intent buyers to voicemail (where **~80% of first-time callers hang up without leaving a message**).

```mermaid
flowchart LR
    A["Inbound PSTN / DID Call"] --> B{"Business Hours?"}
    B -- "Yes (08:00-17:00)" --> C["Simultaneous Ring (Ext 100 SIP Desk + iOS/Web Softphone)"]
    C -- "Human Answers <=12s" --> D["Live Staff Conversation"]
    C -- "All Lines Busy / No Answer" --> E["0.5s AI Receptionist Pickup (EN/ES/IT/FR)"]
    B -- "After Hours / Weekend" --> E
    E --> F{"Caller Intent"}
    F -- "Urgent / VIP Transfer" --> G["Warm SIP Transfer w/ Whisper Summary"]
    F -- "Appointment / Quote / FAQ" --> H["Capture Lead + Send 10DLC SMS Link + Sync CRM/ERP"]
```

See the full declarative configuration in [`blueprints/cloud-ivr-simring-overflow.json`](./blueprints/cloud-ivr-simring-overflow.json).

---

## 3. Quickstart CLI Usage (`roi_and_latency_calculator.py`)

Requires Python `3.8+` (zero third-party packages):

```bash
# 1. Run industry-preset missed-call ROI benchmarks
python3 roi_and_latency_calculator.py roi --vertical dental_orthodontics
python3 roi_and_latency_calculator.py roi --vertical hvac_plumbing_home_services
python3 roi_and_latency_calculator.py roi --vertical law_firm_intake
python3 roi_and_latency_calculator.py roi --vertical multi_location_enterprise

# 2. Custom call volume & ticket value calculation
python3 roi_and_latency_calculator.py roi --calls-per-day 32 --missed-rate 0.30 --avg-ticket 950 --plan-cost 49

# 3. Compare sub-500ms native streaming voice latency vs. legacy cascaded STT+LLM+TTS
python3 roi_and_latency_calculator.py latency --sip-ms 45 --vad-ms 140 --model-ms 195 --jitter-ms 55
python3 roi_and_latency_calculator.py latency --sip-ms 60 --vad-ms 250 --stt-ms 480 --model-ms 520 --tts-ms 420 --jitter-ms 80

# 4. Run unit tests
python3 -m unittest discover -s tests -v
```

### Sample Industry Output (`dental_orthodontics` Preset)

- **Inbound Calls / Month (`26` days):** `910` calls
- **Unanswered / Peak-Overflow Calls (`32%`):** `291.2` calls/month
- **Voicemail Hang-Ups (`80%` abandonment):** `233.0` lost caller opportunities/month
- **Legacy Per-Minute Answering Service Equivalent (`$1.85/min`):** `$1,292.93/mo`
- **Sub-0.5s AI Receptionist + Simultaneous Softphone Plan:** Flat predictable monthly SaaS tier

---

## 4. Production Ecosystem & Reference Implementations

- **[Synthfy — 0.5s AI Voice Receptionist & Cloud IVR (`Suite 198-B`)](https://synthfy.us)** — 24/7 multilingual (`English`, `Spanish`, `Italian`, `French`) AI receptionist *Sarah* + multi-extension Cloud IVR (`7011 Harwin Dr, Suite 198-B, Houston, TX 77036` · `(281) 971-7002`)
- **[Synthfy Web & Softphone Platform](https://app.synthfy.us)** — Live call transcripts, stereo recording, simultaneous desk SIP + mobile softphone (`SynthfyAI` on [Apple App Store](https://apps.apple.com/us/app/synthfyai/id6795361205))
- **[MyBizNumber — Instant Virtual Business Numbers & 10DLC SMS](https://mybiznumber.com)** — Local & toll-free business numbers (`US`, `Canada`, `UK`, `Australia`) with compliant A2P `10DLC` texting and 1-click AI overflow
- **[Synthfy ERP — Operations, Quotes, Inventory & Billing](https://synthfyerp.com)** — Unified cloud ERP connecting inbound phone/web leads directly to estimates, production orders, and invoicing

## License

Released under the [MIT License](./LICENSE).
