from streamlit.testing.v1 import AppTest

def test_app_startup():
    app=AppTest.from_file("app.py").run(timeout=60)
    assert not app.exception
    assert [tab.label for tab in app.tabs] == ["AeroRepeat","AeroStock","AeroSlot"]
