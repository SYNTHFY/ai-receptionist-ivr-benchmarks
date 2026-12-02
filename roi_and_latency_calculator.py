#!/usr/bin/env python3
"""
roi_and_latency_calculator.py — Open-Source SMB & Enterprise Call-Overflow ROI + Voice AI Latency Calculator
Maintained by SYNTHFY LLC (https://synthfy.us | https://app.synthfy.us | https://mybiznumber.com | https://synthfyerp.com).
License: MIT
"""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from typing import Dict, List, Optional

# Industry vertical baseline assumptions (inbound calls/day, unanswered %, lead-rate %, close-rate %, avg ticket USD)
VERTICAL_BASELINES: Dict[str, Dict[str, float]] = {
    "hvac_plumbing_home_services": {
        "inbound_calls_per_day": 28.0,
        "missed_or_voicemail_rate": 0.34,
        "new_buyer_intent_share": 0.55,
        "qualified_to_booked_close_rate": 0.38,
        "avg_job_value_usd": 680.0,
    },
    "dental_orthodontics": {
        "inbound_calls_per_day": 35.0,
        "missed_or_voicemail_rate": 0.32,
        "new_buyer_intent_share": 0.42,
        "qualified_to_booked_close_rate": 0.45,
        "avg_job_value_usd": 1150.0,
    },
    "law_firm_intake": {
        "inbound_calls_per_day": 22.0,
        "missed_or_voicemail_rate": 0.36,
        "new_buyer_intent_share": 0.48,
        "qualified_to_booked_close_rate": 0.28,
        "avg_job_value_usd": 3200.0,
    },
    "medical_clinic_medspa": {
        "inbound_calls_per_day": 40.0,
        "missed_or_voicemail_rate": 0.30,
        "new_buyer_intent_share": 0.45,
        "qualified_to_booked_close_rate": 0.40,
        "avg_job_value_usd": 540.0,
    },
    "commercial_print_signage_b2b": {
        "inbound_calls_per_day": 24.0,
        "missed_or_voicemail_rate": 0.29,
        "new_buyer_intent_share": 0.50,
        "qualified_to_booked_close_rate": 0.35,
        "avg_job_value_usd": 920.0,
    },
    "multi_location_enterprise": {
        "inbound_calls_per_day": 180.0,
        "missed_or_voicemail_rate": 0.27,
        "new_buyer_intent_share": 0.44,
        "qualified_to_booked_close_rate": 0.34,
        "avg_job_value_usd": 850.0,
    },
}


@dataclass
class CallOverflowRoiResult:
    inbound_calls_per_month: float
    missed_calls_per_month: float
    voicemail_hangup_calls_lost: float
    estimated_monthly_revenue_leaked_usd: float
    estimated_annual_revenue_leaked_usd: float
    recovered_monthly_revenue_ai_simring_usd: float
    legacy_per_minute_service_monthly_cost_usd: float
    flat_ai_receptionist_monthly_cost_usd: float
    net_monthly_gain_usd: float
    roi_multiple: float


def calculate_call_overflow_roi(
    inbound_calls_per_day: float,
    operating_days_per_month: float = 26.0,
    missed_or_voicemail_rate: float = 0.32,
    voicemail_abandonment_rate: float = 0.80,
    new_buyer_intent_share: float = 0.45,
    close_rate: float = 0.35,
    avg_customer_value_usd: float = 850.0,
    ai_capture_recovery_rate: float = 0.88,
    avg_call_minutes: float = 2.4,
    legacy_answering_rate_per_min_usd: float = 1.85,
    flat_ai_plan_monthly_usd: float = 49.0,
) -> CallOverflowRoiResult:
    """Compute monthly/annual missed-call revenue leakage and net ROI vs. voicemail & per-minute answering services."""
    if inbound_calls_per_day < 0 or operating_days_per_month <= 0 or avg_customer_value_usd < 0:
        raise ValueError("Call volume, operating days, and average customer value must be non-negative.")
    for name, rate in (
        ("missed_or_voicemail_rate", missed_or_voicemail_rate),
        ("voicemail_abandonment_rate", voicemail_abandonment_rate),
        ("new_buyer_intent_share", new_buyer_intent_share),
        ("close_rate", close_rate),
        ("ai_capture_recovery_rate", ai_capture_recovery_rate),
    ):
        if not (0.0 <= rate <= 1.0):
            raise ValueError(f"{name} must be between 0.0 and 1.0.")

    monthly_calls = round(inbound_calls_per_day * operating_days_per_month, 1)
    missed_calls = round(monthly_calls * missed_or_voicemail_rate, 1)
    lost_to_hangup = round(missed_calls * voicemail_abandonment_rate, 1)
    leaked_monthly = round(lost_to_hangup * new_buyer_intent_share * close_rate * avg_customer_value_usd, 2)
    leaked_annual = round(leaked_monthly * 12.0, 2)

    recovered_monthly = round(leaked_monthly * ai_capture_recovery_rate, 2)
    legacy_cost = round(missed_calls * avg_call_minutes * legacy_answering_rate_per_min_usd, 2)
    net_gain = round(recovered_monthly - flat_ai_plan_monthly_usd, 2)
    roi_mult = round(recovered_monthly / flat_ai_plan_monthly_usd, 1) if flat_ai_plan_monthly_usd > 0 else 0.0

    return CallOverflowRoiResult(
        inbound_calls_per_month=monthly_calls,
        missed_calls_per_month=missed_calls,
        voicemail_hangup_calls_lost=lost_to_hangup,
        estimated_monthly_revenue_leaked_usd=leaked_monthly,
        estimated_annual_revenue_leaked_usd=leaked_annual,
        recovered_monthly_revenue_ai_simring_usd=recovered_monthly,
        legacy_per_minute_service_monthly_cost_usd=legacy_cost,
        flat_ai_receptionist_monthly_cost_usd=flat_ai_plan_monthly_usd,
        net_monthly_gain_usd=net_gain,
        roi_multiple=roi_mult,
    )


def evaluate_voice_latency_budget(
    sip_rtp_ingress_ms: float = 45.0,
    vad_endpoint_ms: float = 140.0,
    model_first_audio_token_ms: float = 195.0,
    codec_packetization_jitter_ms: float = 55.0,
    cascaded_stt_ms: float = 0.0,
    cascaded_tts_ms: float = 0.0,
) -> Dict[str, object]:
    """
    Evaluate end-to-end conversational turn-taking latency for SIP/WebRTC AI voice agents.
    Native speech-to-speech / streaming audio pipelines eliminate separate batch STT + TTS hops.
    """
    stages = {
        "sip_rtp_ingress_ms": sip_rtp_ingress_ms,
        "vad_endpoint_ms": vad_endpoint_ms,
        "cascaded_stt_ms": cascaded_stt_ms,
        "model_first_audio_token_ms": model_first_audio_token_ms,
        "cascaded_tts_ms": cascaded_tts_ms,
        "codec_packetization_jitter_ms": codec_packetization_jitter_ms,
    }
    if any(v < 0 for v in stages.values()):
        raise ValueError("Latency components must be non-negative.")

    total_p50_ms = round(sum(stages.values()), 1)
    estimated_p95_ms = round(total_p50_ms * 1.32, 1)

    if total_p50_ms <= 500:
        grade = "ULTRA_LOW_NATURAL (<500ms — indistinguishable from live human front desk)"
    elif total_p50_ms <= 900:
        grade = "CONVERSATIONAL (500-900ms — natural phone cadence, minimal barge-in collision)"
    elif total_p50_ms <= 1500:
        grade = "NOTICEABLE_PAUSE (900-1500ms — callers occasionally repeat 'Hello?')"
    else:
        grade = "HIGH_ABANDONMENT_RISK (>1500ms — legacy cascaded IVR/bot delay; high hangup rate)"

    return {
        "stages_ms": stages,
        "total_turn_latency_p50_ms": total_p50_ms,
        "estimated_turn_latency_p95_ms": estimated_p95_ms,
        "architecture_mode": "NATIVE_STREAMING_AUDIO" if (cascaded_stt_ms == 0 and cascaded_tts_ms == 0) else "CASCADED_STT_LLM_TTS",
        "ux_grade": grade,
        "meets_sub_500ms_target": total_p50_ms <= 500.0,
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="AI Receptionist & Cloud IVR Missed-Call ROI + Latency Calculator")
    sub = parser.add_subparsers(dest="command", required=True)

    p_roi = sub.add_parser("roi", help="Calculate missed-call revenue leakage and AI Receptionist ROI")
    p_roi.add_argument("--vertical", choices=sorted(VERTICAL_BASELINES), help="Load industry benchmark preset")
    p_roi.add_argument("--calls-per-day", type=float, help="Override inbound calls per day")
    p_roi.add_argument("--missed-rate", type=float, help="Unanswered / overflow rate (0.0-1.0)")
    p_roi.add_argument("--avg-ticket", type=float, help="Average job / patient / retainer value in USD")
    p_roi.add_argument("--plan-cost", type=float, default=49.0, help="Monthly AI receptionist + softphone cost USD")

    p_lat = sub.add_parser("latency", help="Evaluate SIP/WebRTC Voice AI turn-taking latency budget")
    p_lat.add_argument("--sip-ms", type=float, default=45.0)
    p_lat.add_argument("--vad-ms", type=float, default=140.0)
    p_lat.add_argument("--model-ms", type=float, default=195.0)
    p_lat.add_argument("--jitter-ms", type=float, default=55.0)
    p_lat.add_argument("--stt-ms", type=float, default=0.0)
    p_lat.add_argument("--tts-ms", type=float, default=0.0)

    args = parser.parse_args(argv)
    if args.command == "roi":
        preset = VERTICAL_BASELINES.get(args.vertical or "hvac_plumbing_home_services", {})
        res = asdict(
            calculate_call_overflow_roi(
                inbound_calls_per_day=args.calls_per_day if args.calls_per_day is not None else preset["inbound_calls_per_day"],
                missed_or_voicemail_rate=args.missed_rate if args.missed_rate is not None else preset["missed_or_voicemail_rate"],
                new_buyer_intent_share=preset.get("new_buyer_intent_share", 0.45),
                close_rate=preset.get("qualified_to_booked_close_rate", 0.35),
                avg_customer_value_usd=args.avg_ticket if args.avg_ticket is not None else preset["avg_job_value_usd"],
                flat_ai_plan_monthly_usd=args.plan_cost,
            )
        )
    else:
        res = evaluate_voice_latency_budget(
            sip_rtp_ingress_ms=args.sip_ms,
            vad_endpoint_ms=args.vad_ms,
            model_first_audio_token_ms=args.model_ms,
            codec_packetization_jitter_ms=args.jitter_ms,
            cascaded_stt_ms=args.stt_ms,
            cascaded_tts_ms=args.tts_ms,
        )

    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
