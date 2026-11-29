"""Real PDF and Office file content lookup, scoped result retrieval and revoke."""
import sys,tempfile,time,unittest,zipfile,io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from local_files import LocalFiles
from presentation import create_session
from result_files import ResultFiles

def office(path,entry,text):
    with zipfile.ZipFile(path,'w') as z:
        z.writestr(entry,'<?xml version="1.0" encoding="UTF-8"?><root xmlns:x="urn:fixture"><x:t>'+text+'</x:t></root>')

class Documents(unittest.TestCase):
    def test_scoped_content(self):
        with tempfile.TemporaryDirectory(dir=Path.home(),prefix='mvr-v04-docs-') as d:
            root=Path(d)
            docs=root/'documents';docs.mkdir()
            office(docs/'opaque1.docx','word/document.xml','春季廣告預算九萬元')
            office(docs/'opaque2.xlsx','xl/sharedStrings.xml','春季廣告預算十二萬元')
            office(docs/'opaque3.pptx','ppt/slides/slide1.xml','春季廣告預算二十萬元')
            (docs/'opaque4.txt').write_text('春季廣告預算五萬元',encoding='utf-8')
            state,fixture=create_session(root/'pdf-fixtures')
            (docs/'opaque5.pdf').write_bytes(next((fixture/'Downloads').glob('*.pdf')).read_bytes())
            e=LocalFiles(root/'state',discover=lambda mode:[(docs,'documents')])
            try:
                e.set_scope('personal')
                deadline=time.monotonic()+10
                while e.state=='scanning' and time.monotonic()<deadline:time.sleep(.02)
                self.assertEqual(e.state,'complete')
                r=e.search('幫我找內容包含「春季廣告預算」的文件')
                self.assertEqual(set(r['selected']),{'opaque1.docx','opaque2.xlsx','opaque3.pptx','opaque4.txt'})
                r=e.search('幫我找內容包含「Synthetic campaign proposal」的 PDF')
                self.assertEqual(r['selected'],['opaque5.pdf'])
                rid=r['local_results'][0]['id']
                got=ResultFiles(root/'state',e).get('local',rid,'download')
                self.assertEqual(got['data'],(docs/'opaque5.pdf').read_bytes())
                e.set_scope(None)
                with self.assertRaises(PermissionError):e.search('找內容包含「春季」的文件')
                with self.assertRaises(PermissionError):ResultFiles(root/'state',e).get('local',rid,'download')
            finally:e.close()
if __name__=='__main__':unittest.main(verbosity=2)
