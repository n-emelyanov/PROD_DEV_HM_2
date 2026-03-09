import pytest
from unittest.mock import patch, Mock
from src.weather_03.weather_wrapper import WeatherWrapper


def test_weather_wrapper():
    wrapper = WeatherWrapper("test_key")
    
    # Кэш
    wrapper.location_cache = {"Moscow": "123"}
    assert wrapper.get_location_key("Moscow") == "123"
    
    # Город не найден
    with patch.object(wrapper, 'get_response_city', return_value=[]):
        with pytest.raises(ValueError, match='City London not found'):
            wrapper.get_location_key("London")
    
    # get_temperature
    with patch.object(wrapper, 'get_location_key', return_value="123"), \
         patch.object(wrapper, 'get_response_city', return_value=[{"Temperature": {"Metric": {"Value": 25.5}}}]):
        assert wrapper.get_temperature("Moscow") == 25.5
    
    # get_tomorrow_temperature
    with patch.object(wrapper, 'get_location_key', return_value="123"), \
         patch.object(wrapper, 'get_response_city', return_value={"DailyForecasts": [None, {"Temperature": {"Maximum": {"Value": 30.0}}}]}):
        assert wrapper.get_tomorrow_temperature("Moscow") == 30.0
    
    # find_diff_two_cities
    with patch.object(wrapper, 'get_temperature', side_effect=[20, 15]):
        assert wrapper.find_diff_two_cities("Moscow", "Spb") == 5
    
    # get_diff_string (colder/warmer)
    with patch.object(wrapper, 'get_temperature', side_effect=[10, 20]):
        assert wrapper.get_diff_string("Moscow", "Spb") == "Weather in Moscow is colder than in Spb by 10 degrees"
    
    with patch.object(wrapper, 'get_temperature', side_effect=[20, 10]):
        assert wrapper.get_diff_string("Moscow", "Spb") == "Weather in Moscow is warmer than in Spb by 10 degrees"
    
    # get_tomorrow_diff - все варианты
    with patch.object(wrapper, 'get_temperature', return_value=10), \
         patch.object(wrapper, 'get_tomorrow_temperature', return_value=15):  # diff=5 >3
        assert "much warmer" in wrapper.get_tomorrow_diff("Moscow")
    
    with patch.object(wrapper, 'get_temperature', return_value=10), \
         patch.object(wrapper, 'get_tomorrow_temperature', return_value=12):  # diff=2 >0.5
        assert "warmer" in wrapper.get_tomorrow_diff("Moscow")
    
    with patch.object(wrapper, 'get_temperature', return_value=10), \
         patch.object(wrapper, 'get_tomorrow_temperature', return_value=5):  # diff=-5 <-3
        assert "much colder" in wrapper.get_tomorrow_diff("Moscow")
    
    with patch.object(wrapper, 'get_temperature', return_value=10), \
         patch.object(wrapper, 'get_tomorrow_temperature', return_value=8):  # diff=-2 <-0.5
        assert "colder" in wrapper.get_tomorrow_diff("Moscow")
    
    with patch.object(wrapper, 'get_temperature', return_value=10), \
         patch.object(wrapper, 'get_tomorrow_temperature', return_value=10.2):  # diff=0.2
        assert "the same" in wrapper.get_tomorrow_diff("Moscow")


def test_weather_wrapper_get_response_city():
    wrapper = WeatherWrapper("test_key")
    
    # Ошибка статуса
    mock_response = Mock()
    mock_response.status_code = 404
    with patch.object(wrapper, 'get', return_value=mock_response):
        with pytest.raises(AttributeError, match='Incorrect city'):
            wrapper.get_response_city("Moscow", "url")
    
    # Успешный ответ
    mock_response.status_code = 200
    mock_response.json.return_value = {"test": "data"}
    with patch.object(wrapper, 'get', return_value=mock_response):
        assert wrapper.get_response_city("Moscow", "url") == {"test": "data"}
