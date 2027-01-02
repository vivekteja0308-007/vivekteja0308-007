import unittest, json, datetime as dt, xml.etree.ElementTree as ET
from pathlib import Path
from engineering_activity_city import validate, render, CalendarParser
P=Path(__file__).resolve().parents[1]/'assets'
class CityTests(unittest.TestCase):
    def test_real_snapshot(self):
        data=validate(json.loads((P/'engineering-activity-city.json').read_text()))
        svg=render(data);tree=ET.fromstring(svg)
        ns={'s':'http://www.w3.org/2000/svg'}
        expected=sum(d['count']>0 for d in data['days'])
        self.assertEqual(len([t for t in tree.findall('.//s:g/s:title',ns)]),expected)
        self.assertIn(f'{sum(d["count"] for d in data["days"])} contributions',tree.find('s:desc',ns).text)
        self.assertTrue(tree.findall('.//s:animate',ns) or expected==0)
    def test_reject_invalid_dates(self):
        data=json.loads((P/'engineering-activity-city.json').read_text())
        data['days'][1]['date']=data['days'][0]['date']
        with self.assertRaises(ValueError):validate(data)
    def test_zero_activity(self):
        data=json.loads((P/'engineering-activity-city.json').read_text())
        for d in data['days']:d['count']=0
        ET.fromstring(render(data))
    def test_high_activity(self):
        data=json.loads((P/'engineering-activity-city.json').read_text())
        for d in data['days']:d['count']=2
        ET.fromstring(render(data))
    def test_public_parser(self):
        p=CalendarParser()
        p.feed('<td id="d" data-date="2026-08-01" data-level="1"></td><tool-tip for="d">3 contributions on August 1st.</tool-tip>')
        self.assertEqual(p.cells['d'],'2026-08-01');self.assertTrue(p.labels['d'].startswith('3 contributions'))
if __name__=='__main__':unittest.main()
