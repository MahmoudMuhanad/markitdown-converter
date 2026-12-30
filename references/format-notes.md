# MarkItDown formats, dependencies, and caveats

This guide summarizes the upstream MarkItDown README. The upstream project may add, change, or remove converters; consult the repository README and release notes when exact current support matters.

## Formats listed by the upstream README

- PDF
- PowerPoint
- Word
- Excel
- Images (EXIF metadata and optional captioning)
- Audio (metadata and optional speech transcription)
- HTML
- Text-based formats such as CSV, JSON, and XML
- ZIP archives (iterates over contents)
- EPUB
- YouTube URLs
- Outlook messages through an optional dependency
- Additional formats may be available through third-party plugins

The README describes supported categories rather than promising that every variant or legacy extension will convert equally well. Availability can depend on optional dependencies and the exact input structure.

## Python and installation

The upstream README currently specifies Python 3.10 through 3.14 and recommends using a virtual environment.

Install all optional dependencies:

```bash
python -m pip install 'markitdown[all]'
```

Install a smaller set of optional format dependencies:

```bash
python -m pip install 'markitdown[pdf,docx,pptx,xlsx,xls]'
```

Optional extras documented upstream include:

| Extra | Purpose |
|---|---|
| `all` | All optional dependencies |
| `pptx` | PowerPoint |
| `docx` | Word |
| `xlsx` | Excel `.xlsx` |
| `xls` | Legacy Excel `.xls` |
| `pdf` | PDF |
| `outlook` | Outlook messages |
| `az-doc-intel` | Azure Document Intelligence integration |
| `az-content-understanding` | Azure Content Understanding integration |
| `audio-transcription` | Audio transcription for WAV and MP3 |
| `youtube-transcription` | YouTube transcription |

Use the extra matching the file type rather than installing everything when the environment is constrained.

## CLI examples

```bash
markitdown input.pdf -o output.md
markitdown input.docx -o output.md
markitdown input.pptx -o output.md
markitdown input.xlsx -o output.md
markitdown --list-plugins
markitdown --use-plugins input.pdf -o output.md
```

## Python API example

```python
from markitdown import MarkItDown

converter = MarkItDown(enable_plugins=False)
result = converter.convert_local("input.pdf")
markdown = result.markdown
```

Use `convert_local()` when the input is a local file. The broader `convert()` method can handle local files, remote URIs, and streams; choose the narrowest API appropriate to the task.

## OCR, image understanding, and cloud services

- Basic image conversion can include EXIF metadata; it does not guarantee OCR of text inside an image.
- Image captioning and speech transcription may rely on web-hosted services.
- The optional `markitdown-ocr` plugin can add OCR for supported Office/PDF formats when configured with an LLM vision client and model. The plugin and model/API access are separate dependencies and must be explicitly configured.
- Azure Document Intelligence supports cloud-based document layout/OCR workflows.
- Azure Content Understanding adds multimodal and structured extraction workflows, including video. Calls to Azure services may be billable.

Do not route content to cloud services unless the user explicitly approves the service, data transfer, and any cost.

## Upstream security guidance

MarkItDown runs with the privileges of the current process. Validate untrusted inputs, restrict file paths and network access as appropriate, and apply resource limits. Use `convert_local()` for local-only input, or `convert_stream()` / `convert_response()` when tighter control over the input source is needed.

## Official sources

- Project README: https://github.com/microsoft/markitdown
- PyPI: https://pypi.org/project/markitdown/
- OCR plugin: https://github.com/microsoft/markitdown/tree/main/packages/markitdown-ocr
- Azure Document Intelligence: https://learn.microsoft.com/azure/ai-services/document-intelligence/
- Azure Content Understanding: https://learn.microsoft.com/azure/ai-services/content-understanding/
