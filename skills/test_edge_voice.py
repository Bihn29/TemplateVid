"""Offline regression tests for explicit Edge narration."""
import asyncio
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'templatevid' / 'scripts'))
import narrate_edge as edge


async def chunks(*items):
    for item in items:
        yield item


class TestEdge(unittest.TestCase):
    def test_opt_in_required(self):
        proc = subprocess.run([sys.executable, '-B', '-X', 'utf8', edge.__file__,
                               'unused.txt', '--out', '.'], capture_output=True)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn('Chưa cho phép', proc.stderr.decode('utf-8'))

    def test_clock(self):
        a = dict(type='audio', data=b'fixture')
        b = dict(type='WordBoundary', offset=1000000, duration=3000000, text='Đá')
        c = dict(b, text='xanh', offset=4000000)
        audio, words = asyncio.run(edge.collect(chunks(a,b,c)))
        self.assertEqual(audio, b'fixture')
        self.assertEqual(words[0], dict(word='Đá', start=0.1, end=0.4))
        self.assertEqual(words[1]['end'], 0.7)
        self.assertEqual(asyncio.run(edge.collect(chunks(a)))[1], [])

    def test_no_audio_and_bad_time(self):
        b = dict(type='WordBoundary', offset=0, duration=3000000, text='mưa')
        for items in ((b,), (b,b), (dict(b,duration=-1),)):
            with self.assertRaises(ValueError):
                asyncio.run(edge.collect(chunks(*items)))
