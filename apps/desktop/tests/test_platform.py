"""Kiểm tra các thư viện hệ thống có dùng được trên máy đang chạy test không."""
import speech_recognition as sr
import webrtcvad


def test_entry_point_imports():
    import fia.__main__  # noqa: F401


def test_flac_encoder_runs():
    assert sr.AudioData(b"\0\0" * 16000, 16000, 2).get_flac_data()[:4] == b"fLaC"


def test_vad_runs():
    assert webrtcvad.Vad(3).is_speech(b"\0\0" * 480, 16000) is False
