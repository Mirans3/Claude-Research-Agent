# Research Workspace
A Claude for VS Code research setup for articles, podcasts, and PDF documents. Open this folder in VS Code, sign in to the Claude extension, then use the commands in `.claude/commands` or the prompt files in `AgenticResearch/prompts`.

## Installation

### Prerequisites
- Python 3.9 or higher
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) (required for `ocrmypdf`)
  - macOS: `brew install tesseract`
  - Linux: `sudo apt-get install tesseract-ocr`
  - Windows: Download from [GitHub releases](https://github.com/UB-Mannheim/tesseract/wiki)

### Setup
1. Clone this repository:
   ```bash
   git clone <your-repo-url>
   cd Research-Claude
   ```

2. Create and activate a virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Research Briefs from Articles
1. Open `AgenticResearch/prompts/Claude_Research_Summarizer.md`.
2. Paste an article under **SOURCE MATERIAL**, select all, run **Ask Claude**.

### Podcast Summaries
Use `AgenticResearch/prompts/Claude_Podcast_Summarizer.md`.

### PDF Ingestion
Extract text and images from PDFs into research briefs:
```bash
python AgenticResearch/scripts/ingest_pdf.py "path/to/file.pdf" "Document Title"
```

This will:
- Extract all text from the PDF
- Save images larger than 280x180px to a `_media` folder
- Create a dated research brief in `AgenticResearch/research/`
- Include figure captions and references

### Create New Brief
Create a dated brief file manually:
```bash
python AgenticResearch/scripts/new_brief.py "Title here"
```

## Project Structure
```
.
├── .claude/commands/       # Custom Claude commands
├── AgenticResearch/
│   ├── prompts/           # Research prompt templates
│   ├── research/          # Generated research briefs
│   ├── scripts/           # Automation scripts
│   └── sources/           # Source PDFs and media
├── requirements.txt       # Python dependencies
└── README.md
```

## Notes
- The `.gitignore` excludes PDFs, generated research briefs, and media folders
- Virtual environment (`.venv/`) is excluded from version control
- Research outputs are stored in `AgenticResearch/research/` with timestamps
