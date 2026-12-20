from pathlib import Path
from streamlit.testing.v1 import AppTest

def test_app_startup():
    app=AppTest.from_file(Path(__file__).resolve().parents[1] / "app.py").run(timeout=60)
    assert not app.exception
    app.radio[1].set_value("Canlı analiz").run(timeout=60)
    assert not app.exception
    assert [tab.label for tab in app.tabs] == ["AeroRepeat","AeroStock","AeroSlot","Genel değerlendirme"]
