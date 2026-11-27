from dataclasses import fields, replace
import unittest

from hmaos.cotton_advisory_service import (Observation, EvidencePacket, ReceivedFeedback,
                                         FrozenModel, ForcingDay, advise)


class CottonServiceTest(unittest.TestCase):
    def setUp(self):
        self.model=FrozenModel(.3,-.3,(-.1,0,.1),(-.1,0,.1),"model-sha")
        self.obs=Observation("2023-05-01","2023-05-11",.4,"soil-record")
        self.packet=EvidencePacket("2023-05-11","E","p",self.obs,None,160,"soil-source","assumed_replay")

    def test_current_answer_is_not_in_service_schema(self):
        self.assertFalse({"target","target_alert","outcome"}&{f.name for f in fields(EvidencePacket)})
        with self.assertRaises(TypeError):
            EvidencePacket(**{**{f.name:getattr(self.packet,f.name) for f in fields(EvidencePacket)},"target":.9})

    def test_missing_forcing_has_explicit_abstention_and_no_irrigation_action(self):
        result=advise(self.packet,self.model,method="flux_online")
        self.assertIsNone(result["advice"])
        self.assertEqual(result["reason"],"missing_forcing_or_soil")
        self.assertNotIn("irrigation_mm",result)
        self.assertEqual(result["receipt_basis"],"assumed_replay")

    def test_same_day_future_or_early_feedback_rejected(self):
        for origin,received in (("2023-05-11","2023-05-11"),("2023-05-01","2023-05-12"),
                                ("2023-05-02","2023-05-11")):
            feedback=ReceivedFeedback(origin,received,.4,.5,"E","p","source")
            with self.assertRaises(ValueError):advise(self.packet,self.model,method="flux_online",feedback=(feedback,))
        good=ReceivedFeedback("2023-05-01","2023-05-11",.4,.5,"E","p","source")
        advise(self.packet,self.model,method="flux_online",feedback=(good,))
        with self.assertRaises(ValueError):advise(self.packet,self.model,method="flux_online",feedback=(good,good))

    def test_unreceived_observation_and_live_mode_rejected(self):
        with self.assertRaises(ValueError):
            advise(replace(self.packet,observation=replace(self.obs,received_on="2023-05-12")),self.model,method="cost")
        with self.assertRaises(ValueError):
            advise(replace(self.packet,mode="live_irrigation"),self.model,method="cost")

    def test_forcing_must_cover_interior_days_only(self):
        daily=tuple(ForcingDay(f"2023-05-{i:02d}",f"2023-05-{i+1:02d}",5,0,0,"source") for i in range(2,11))
        packet=replace(self.packet,forcing=daily)
        result=advise(packet,self.model,method="flux")
        self.assertAlmostEqual(result["forecast"],.4+.3*45/160)
        for bad in (daily[:-1],daily+daily[:1],daily+(ForcingDay("2023-05-11","2023-05-11",99,0,0,"source"),)):
            with self.assertRaises(ValueError):advise(replace(packet,forcing=bad),self.model,method="flux")


if __name__ == "__main__":unittest.main()
