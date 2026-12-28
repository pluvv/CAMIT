import pytest

from camit.audio import LocalAudioTranscriber


def test_audio_transcriber_requires_local_model_directory(tmp_path):
    with pytest.raises(FileNotFoundError, match="model directory"):
        LocalAudioTranscriber(tmp_path / "missing")


def test_audio_transcriber_validates_device_and_beam_size(tmp_path):
    model = tmp_path / "model"
    model.mkdir()
    with pytest.raises(ValueError, match="device"):
        LocalAudioTranscriber(model, device="remote")
    with pytest.raises(ValueError, match="beam_size"):
        LocalAudioTranscriber(model, beam_size=0)


def test_audio_transcriber_formats_local_segments(tmp_path):
    model = tmp_path / "model"
    model.mkdir()
    audio = tmp_path / "sample.wav"
    audio.write_bytes(b"fake")
    transcriber = LocalAudioTranscriber(model)

    class Segment:
        start = 0.5
        end = 2.0
        text = " Local transcript "

    class FakeModel:
        def transcribe(self, path, **kwargs):
            return [Segment()], None

    transcriber._model = FakeModel()
    assert transcriber.transcribe_text(audio) == "[0.50-2.00] Local transcript"
