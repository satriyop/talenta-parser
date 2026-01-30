---
name: python-pdf-parsing
description: Python PDF processing patterns using PyMuPDF (fitz) and pdfplumber. Use when extracting text from PDFs, converting pages to images, handling multi-column layouts, parsing tables, or working with PDF metadata. Covers gotchas for both libraries and multi-provider AI vision integration (OpenAI image-based, Anthropic native PDF).
---

# Python PDF Processing

## Library Selection

| Task | Library | Why |
|------|---------|-----|
| Fast text extraction | PyMuPDF (`fitz`) | ~0.5s per file, C-based |
| Table extraction | `pdfplumber` | 96% table accuracy |
| Page-to-image | PyMuPDF (`fitz`) | Built-in, fast |
| Image manipulation | Pillow (`PIL`) | Resize, format convert |
| AI vision (OpenAI) | base64 PNG images | No native PDF support |
| AI vision (Anthropic) | Raw PDF bytes | Native PDF support |

## PyMuPDF (fitz) Patterns

### Import
```python
import fitz  # NOT import pymupdf — package is pymupdf, module is fitz
```

### Open + Extract Text
```python
doc = fitz.open(path)            # from file
doc = fitz.open(stream=pdf_bytes, filetype="pdf")  # from bytes

for page in doc:
    text = page.get_text()       # plain text
    blocks = page.get_text("dict")["blocks"]  # structured blocks with fonts
doc.close()
```

### Page to Image (PNG bytes)
```python
page = doc[0]
matrix = fitz.Matrix(dpi / 72, dpi / 72)  # 72 DPI is PDF default
pixmap = page.get_pixmap(matrix=matrix)
png_bytes = pixmap.tobytes("png")  # Ready for AI vision
```

### Context Manager Pattern
```python
class PDFDocument:
    @classmethod
    def from_path(cls, path):
        doc = fitz.open(str(path))
        return cls(doc)

    def __enter__(self): return self
    def __exit__(self, *_): self._doc.close()
```

## pdfplumber Patterns

### Text with Better Layout
```python
import pdfplumber

with pdfplumber.open(path) as pdf:
    for page in pdf.pages:
        text = page.extract_text()           # respects layout
        tables = page.extract_tables()       # list of table data
        words = page.extract_words()         # word-level with positions
```

### Fallback Strategy
```python
# PyMuPDF first (faster), pdfplumber fallback (better columns/tables)
text = page.extract_text_pymupdf()
if len(text.strip()) < 10:
    text = page.extract_text_pdfplumber()
```

## AI Vision Integration

### OpenAI — Base64 Images
```python
import base64

images_b64 = [base64.b64encode(png_bytes).decode() for png_bytes in page_images]
content = [{"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}} for b64 in images_b64]
content.insert(0, {"type": "text", "text": prompt})

response = await client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": content}],
    response_format={"type": "json_object"},
)
```

### Anthropic — Native PDF Bytes
```python
import base64

pdf_b64 = base64.standard_b64encode(pdf_bytes).decode()
content = [
    {"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": pdf_b64}},
    {"type": "text", "text": prompt},
]

response = await client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=4096,
    messages=[{"role": "user", "content": content}],
)
# Response may contain ```json wrapper — strip it
```

## Gotchas

- **PyMuPDF import**: Always `import fitz`, never `import pymupdf`
- **pdfplumber close**: Must close documents — use `with` or explicit `.close()`
- **PIL Image.format**: Images created from fitz PNG bytes have `.format = 'PNG'` (not `None`)
- **DPI calculation**: PDF base is 72 DPI. Matrix factor = target_dpi / 72
- **Scanned PDFs**: Text extraction returns empty/garbage. Check `len(text.strip()) < threshold` and fall back to AI vision
- **Multi-column**: pdfplumber handles better than PyMuPDF for column layouts
- **Anthropic JSON**: Response text may be wrapped in ````json ... ```` blocks — use regex to extract
- **Large PDFs**: Convert pages individually to images, don't load all into memory at once
