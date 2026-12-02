import unittest
from roi_and_latency_calculator import (
    calculate_call_overflow_roi,
    evaluate_voice_latency_budget,
)


class TestAiReceptionistBenchmarks(unittest.TestCase):
    def test_call_overflow_roi_positive(self):
        res = calculate_call_overflow_roi(
            inbound_calls_per_day=30,
            operating_days_per_month=26,
            missed_or_voicemail_rate=0.30,
            voicemail_abandonment_rate=0.80,
            new_buyer_intent_share=0.50,
            close_rate=0.35,
            avg_customer_value_usd=800.0,
            flat_ai_plan_monthly_usd=49.0,
        )
        self.assertEqual(res.inbound_calls_per_month, 780.0)
        self.assertEqual(res.missed_calls_per_month, 234.0)
        self.assertGreater(res.estimated_monthly_revenue_leaked_usd, 20000.0)
        self.assertGreater(res.net_monthly_gain_usd, 15000.0)
        self.assertGreater(res.roi_multiple, 100.0)

    def test_latency_budget_streaming_vs_cascaded(self):
        fast = evaluate_voice_latency_budget(45, 140, 195, 55)
        self.assertTrue(fast["meets_sub_500ms_target"])
        self.assertEqual(fast["architecture_mode"], "NATIVE_STREAMING_AUDIO")
        self.assertEqual(fast["total_turn_latency_p50_ms"], 435.0)

        legacy = evaluate_voice_latency_budget(60, 250, 520, 80, cascaded_stt_ms=480, cascaded_tts_ms=420)
        self.assertFalse(legacy["meets_sub_500ms_target"])
        self.assertEqual(legacy["architecture_mode"], "CASCADED_STT_LLM_TTS")
        self.assertGreater(legacy["total_turn_latency_p50_ms"], 1500.0)


if __name__ == "__main__":
    unittest.main()
