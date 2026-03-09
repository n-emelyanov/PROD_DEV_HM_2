from src.simple_library_01.functions import add

def test_add():
    assert add(1, 3) == 4
    assert add(-1, 1) == 0
    assert add(0, 0) == 0
    assert add(-5, -3) == -8


