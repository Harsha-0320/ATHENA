import unittest
from unittest.mock import patch
import weather


class WeatherTests(unittest.TestCase):
    @patch("weather.fetch")
    def test_missing_city(self,fetch):
        self.assertTrue(weather.answer("What is today's weather?")["needs_city"])
        self.assertTrue(weather.answer("How is the weather in my city?")["needs_city"])
        self.assertIsNone(weather.answer("Explain how a weather model works"))
        self.assertIsNone(weather.answer("Sales forecast for June"))
        self.assertIsNone(weather.answer("What is the temperature of the sun?"))
        self.assertEqual(weather.city_for("What is weather in Pune?"),"Pune")
        self.assertEqual(weather.city_for("Weather Mumbai"),"Mumbai")
        fetch.assert_not_called()

    @patch("weather.fetch")
    def test_forecast(self, fetch):
        fetch.side_effect=[dict(results=[dict(name="New Delhi",latitude=28.6,longitude=77.2)]),
            dict(current=dict(time="2026-12-14T12:00",temperature_2m=18,weather_code=0),
                 daily=dict(time=["2026-12-14","2026-12-15"],temperature_2m_min=[12,13],
                            temperature_2m_max=[24,25],precipitation_probability_max=[0,70],weather_code=[2,61]))]
        reply=weather.answer("Will it rain in New Delhi tomorrow?")["reply"]
        self.assertEqual(fetch.call_args_list[0].kwargs["name"],"New Delhi")
        for term in ["rain","70%","2026-12-15","New Delhi"]:
            self.assertIn(term,reply)

    @patch("weather.fetch",side_effect=TimeoutError)
    def test_unavailable(self, fetch):
        self.assertIn("couldn't retrieve",weather.answer("Weather in Pune")["reply"])
