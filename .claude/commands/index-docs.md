---
description: Index a documentation website for semantic search
argument-hint: <url>
---

# Index Documentation Website

Index a documentation website using semantic search with local embeddings.

**URL to index:** {{args}}

## Setup Check

First, verify that the required Python libraries are installed:

```bash
python3 -c "from sentence_transformers import SentenceTransformer; from pypdf import PdfReader; from docx import Document; import numpy as np; print('✓ All libraries installed')"
```

If the check fails, install the required libraries:

```bash
pip install sentence-transformers pypdf python-docx numpy --break-system-packages
```

## Process

1. **Discover pages:**
   - Try to find sitemap.xml at the base URL
   - If no sitemap, crawl recursively (max 5 levels, 500 pages)
   - Use WebFetch tool to fetch pages

2. **For each page:**
   - Extract main content (ignore nav, footer, sidebar)
   - Split into sections by h2/h3 headings
   - Generate 2-3 sentence summary
   - Extract 5-10 keywords

3. **Generate embeddings:**
   - Use sentence-transformers (all-MiniLM-L6-v2 model)
   - Create 384-dimensional embeddings for each section
   - Process in batches of 32

4. **Save index:**
   - Create directory: `~/knowledge/indexed-docs/sites/{site_id}/`
   - Save content.json with all pages and sections
   - Save embeddings.npy with numpy array
   - Update master index at `~/knowledge/indexed-docs/index.json`

5. **Report results:**
   - Number of pages indexed
   - Number of section embeddings generated
   - Total content tokens
   - Storage location

## Implementation

Use the WebFetch tool to discover and fetch pages, then use Python (via Bash tool) to generate embeddings and save the index.

**Important:**
- Wait 1 second between page fetches to be respectful
- Handle 429 errors with retry after 5 seconds
- Skip pages that fail to fetch
- Report summary at the end
