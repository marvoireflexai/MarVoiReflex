"""Bounded, local document content extraction. No document execution or network."""
import io, re, zipfile, unicodedata
from xml.etree import ElementTree as ET

DOC_EXT={'.txt','.md','.csv','.pdf','.docx','.xlsx','.pptx'}
MAX_BYTES=16*1024**2
MAX_XML=2*1024**2
MAX_TEXT=180000

def normalize(text):
    return re.sub(r'\s+','',unicodedata.normalize('NFKC',text).casefold())

def extract_document(raw,ext):
    if len(raw)>MAX_BYTES:raise ValueError('document too large')
    if ext in ('.txt','.md','.csv'):
        try:return raw.decode('utf-8-sig')[:MAX_TEXT]
        except UnicodeDecodeError:return raw.decode('cp950',errors='replace')[:MAX_TEXT]
    if ext=='.pdf':
        from pypdf import PdfReader
        reader=PdfReader(io.BytesIO(raw))
        if reader.is_encrypted:raise ValueError('encrypted PDF')
        return '\n'.join((page.extract_text() or '')[:20000] for page in reader.pages[:25])[:MAX_TEXT]
    if ext not in DOC_EXT:raise ValueError('unsupported document')
    allowed={
        '.docx':r'word/(?:document|header\d+|footer\d+)\.xml',
        '.xlsx':r'xl/(?:sharedStrings|worksheets/sheet\d+)\.xml',
        '.pptx':r'ppt/(?:slides/slide\d+|notesSlides/notesSlide\d+)\.xml'}[ext]
    chunks=[];total=0
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        for item in z.infolist():
            if not re.fullmatch(allowed,item.filename):continue
            if item.file_size>MAX_XML:continue
            if total+item.file_size>8*1024**2:break
            with z.open(item) as f:data=f.read(MAX_XML+1)
            if len(data)>MAX_XML:continue
            # Reject DTD/entity declarations; no ZIP member is extracted to disk.
            if b'<!DOCTYPE' in data.upper() or b'<!ENTITY' in data.upper():continue
            total+=len(data)
            root=ET.fromstring(data)
            chunks.extend(x.text for x in root.iter() if x.tag.split('}')[-1] in ('t','v') and x.text)
            if sum(map(len,chunks))>=MAX_TEXT:break
    return '\n'.join(chunks)[:MAX_TEXT]
