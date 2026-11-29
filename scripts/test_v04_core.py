"""Regression tests for the actual parser, authorized file lookup and CPU configuration."""
import os, sys, tempfile, time, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from local_files import LocalFiles, parse_query, wants_search
from performance import cpu_threads

class Tests(unittest.TestCase):
    def test_natural_queries(self):
        for query,expected in [
            ('幫我找我電腦裡的報價單','報價單'),
            ('可以幫我找一下我之前做的提案簡報嗎','提案'),
            ('幫我找下載資料夾的報價單 PDF','報價單'),
            ('麻煩幫我搜尋「2026 報價單」','2026 報價單'),
            ('找出所有 PDF','')]:
            with self.subTest(query=query):
                self.assertTrue(wants_search(query))
                self.assertEqual(parse_query(query)['keyword'], expected)
    def test_read_only_lookup(self):
        with tempfile.TemporaryDirectory(dir=Path.home(),prefix='mvr-v04-test-') as directory:
            root=Path(directory)
            docs=root/'fixture';docs.mkdir()
            (docs/'2026_報價單.pdf').write_bytes(b'fixture')
            (docs/'2026_提案.pptx').write_bytes(b'fixture')
            engine=LocalFiles(root/'data',discover=lambda mode:[(docs,'documents')])
            try:
                with self.assertRaises(PermissionError):engine.search('找報價單')
                engine.set_scope('personal')
                deadline=time.monotonic()+5
                while engine.state=='scanning' and time.monotonic()<deadline:time.sleep(.02)
                self.assertEqual(engine.state,'complete')
                result=engine.search('幫我找我電腦裡的報價單')
                self.assertEqual(result['selected'],['2026_報價單.pdf'])
                with self.assertRaises(ValueError):engine.search('找出密碼檔案')
                self.assertEqual((docs/'2026_報價單.pdf').read_bytes(),b'fixture')
                (docs/'2026_報價單.pdf').write_bytes(b'changed')
                result=engine.search('幫我找我電腦裡的報價單')
                self.assertEqual(result['selected'],['2026_報價單.pdf'])
                (docs/'新合約.pdf').write_bytes(b'new')
                engine.refresh()
                deadline=time.monotonic()+5
                while engine.state=='scanning' and time.monotonic()<deadline:time.sleep(.02)
                self.assertEqual(engine.search('找新合約')['selected'],['新合約.pdf'])
                engine.close()
                engine=LocalFiles(root/'data',discover=lambda mode:[(docs,'documents')])
                deadline=time.monotonic()+5
                while engine.state=='scanning' and time.monotonic()<deadline:time.sleep(.02)
                self.assertEqual(engine.search('找新合約')['selected'],['新合約.pdf'])
                engine.set_scope(None)
                with self.assertRaises(PermissionError):engine.search('找報價單')
            finally:engine.close()
    def test_threads(self):
        self.assertGreaterEqual(cpu_threads(),1)
        old=os.environ.get('MARVOI_CPU_THREADS')
        try:
            os.environ['MARVOI_CPU_THREADS']='1'
            self.assertEqual(cpu_threads(),1)
        finally:
            if old is None:os.environ.pop('MARVOI_CPU_THREADS',None)
            else:os.environ['MARVOI_CPU_THREADS']=old
if __name__=='__main__':unittest.main(verbosity=2)
