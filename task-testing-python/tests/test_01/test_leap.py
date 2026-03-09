
from src.simple_library_01.functions import is_leap
import pytest

def test_is_leap():
    
    # Год, делящийся на 400 (високосный)
    assert is_leap(2000) is True
    
    # Год, делящийся на 100, но не на 400 (не високосный)
    assert is_leap(1900) is False
    
    # Год, делящийся на 4, но не на 100 (високосный)
    assert is_leap(2004) is True
    
    # Год, не делящийся на 4 (не високосный)
    assert is_leap(2001) is False

    with pytest.raises(AttributeError, match='Year must be greater than 0'):
        is_leap(0)
    
    with pytest.raises(AttributeError, match='Year must be greater than 0'):
        is_leap(-100)