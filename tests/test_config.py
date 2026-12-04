from crisis_atlas.config import countries, settings, sources


def test_settings_load():
    s = settings()
    assert len(countries()) == 12
    assert s["labels"]["emp"]["threshold_main"] == 3.0
    assert s["period"]["calibration_end"] < s["period"]["replay_start"]


def test_every_channel_has_one_exposure():
    for ch in settings()["transmission_channels"].values():
        assert "force" in ch and "exposure" in ch


def test_sources_load():
    assert "global" in sources()
