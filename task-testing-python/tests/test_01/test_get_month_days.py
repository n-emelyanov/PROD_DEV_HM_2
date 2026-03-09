
from src.simple_library_01.functions import get_month_days
import pytest

def test_get_month_days():
    assert get_month_days(1930, 1) == 30
    assert get_month_days(1930, 12) == 30

    assert get_month_days(2023, 1) == 31

    # Февраль в високосный год
    assert get_month_days(2000, 2) == 29
    
    # Февраль в невисокосный год
    assert get_month_days(2001, 2) == 28
    
    # Месяцы с 30 днями
    for month in [4, 6, 9, 11]:
        assert get_month_days(2023, month) == 30

    with pytest.raises(AttributeError, match='Month should be in range'):
        get_month_days(2023, 0)
    
    with pytest.raises(AttributeError, match='Month should be in range'):
        get_month_days(2023, 13)