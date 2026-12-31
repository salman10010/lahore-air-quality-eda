import unittest
import base64
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from filters import load_data, defaults, apply_filters, kpis
from charts import render_all, CHART_NAMES

class DashboardTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df,cls.audit=load_data()
        cls.base=defaults(cls.df)
    def test_data_shape_and_source(self):
        self.assertEqual(self.df.shape,(17544,27))
        self.assertEqual(self.audit["unmatched_weather_rows"],0)
        self.assertEqual(sum(self.audit["remaining_missing"].values()),0)
        self.assertEqual(self.df.time.nunique(),17544)
        self.assertGreaterEqual(self.audit["sources"][0]["raw_columns"],10)
    def test_default_and_reset(self):
        self.assertEqual(len(apply_filters(self.df,self.base)),17544)
        self.assertEqual(kpis(self.df)["average_pm25"],68.53)
        self.assertEqual(kpis(self.df)["high_aqi_hours"],8829)
    def test_date_filter(self):
        d=apply_filters(self.df,{"start":"2024-01-01","end":"2024-01-01"})
        self.assertEqual(len(d),24)
    def test_category(self):
        d=apply_filters(self.df,{"season":"Winter"})
        self.assertEqual(len(d),4344)
        self.assertTrue(d.season.eq("Winter").all())
    def test_slider(self):
        d=apply_filters(self.df,{"pm_min":50,"pm_max":75})
        self.assertGreater(len(d),0)
        self.assertTrue(d.pm2_5.between(50,75).all())
    def test_multiselect(self):
        d=apply_filters(self.df,{"bands":["Moderate","Hazardous"]})
        self.assertEqual(len(d),2765+114)
    def test_literal_search_and_combination(self):
        d=apply_filters(self.df,{"search":"Friday","season":"Winter","pm_min":20,"pm_max":100})
        self.assertGreater(len(d),0)
        self.assertTrue(d.weekday.eq("Friday").all() and d.season.eq("Winter").all())
        self.assertTrue(d.pm2_5.between(20,100).all())
    def test_empty(self):
        d=apply_filters(self.df,{"bands":[]})
        self.assertTrue(d.empty)
        self.assertIsNone(kpis(d)["average_pm25"])
        self.assertEqual(kpis(d)["records"],0)
    def test_invalid_range(self):
        with self.assertRaises(ValueError):apply_filters(self.df,{"start":"2025-01-02","end":"2025-01-01"})
    def test_all_charts(self):
        for dataset in [self.df,apply_filters(self.df,{"season":"Winter","bands":["Hazardous"]}),self.df.iloc[:0]]:
            images=render_all(dataset,"pm2_5")
            self.assertEqual(list(images),CHART_NAMES)
            for image in images.values():self.assertTrue(base64.b64decode(image).startswith(b"\x89PNG"))
if __name__=="__main__":unittest.main()
