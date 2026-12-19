import unittest
from backtest import run


class Backtest(unittest.TestCase):
    def test_no_same_day_leakage(self):
        events = [dict(day=f"2023-01-0{i}", fights=[
            dict(id=str(i), ids=['a', 'b'], outcomes=['W', 'L'], method='Decision')
        ]) for i in range(1, 6)]
        report = run(events)
        self.assertEqual(report['total'], 2)
        events[-1]['fights'][0]['outcomes'] = ['L', 'W']
        updated = run(events)
        self.assertEqual(updated['examples'][0]['confidence'], report['examples'][0]['confidence'])
        self.assertEqual(updated['hits'], report['hits'] - 1)
        events[-1]['day'] = events[-2]['day']
        a, b = run(events)['examples']
        self.assertEqual(a['confidence'], b['confidence'])
