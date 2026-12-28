import pytest

from camit.video import LocalVideoFrameSearch


def test_video_frame_search_validates_interval_before_opening_video(tmp_path):
    model = tmp_path / "model"
    model.mkdir()
    video = LocalVideoFrameSearch(tmp_path / "index.sqlite3", model)
    with pytest.raises(ValueError, match="interval_seconds"):
        video.index_video(tmp_path / "missing.mp4", interval_seconds=0.1)


def test_video_frame_search_requires_existing_model(tmp_path):
    with pytest.raises(FileNotFoundError, match="model directory"):
        LocalVideoFrameSearch(tmp_path / "index.sqlite3", tmp_path / "missing")
