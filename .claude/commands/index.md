---
description: Manage and search the local documentation index (websites, PDFs, Word docs).
argument-hint: <action: docs|search|list|delete> [query or path]
---

# Documentation Indexer & Search

This command allows you to build a local semantic search index from documentation websites and files, and then search it to retrieve relevant context.

## Usage

```bash
/index [subcommand] [arguments]
```

## Subcommands

### 1. Indexing Content

*   **`docs <url>`**
    *   Index a documentation website.
    *   Example: `/index docs https://intersight.com/help/appliance`
    *   *Note: Tries to find a sitemap.xml first, otherwise crawls recursively.*

*   **`file <path>`**
    *   Index a local PDF or Word document.
    *   Example: `/index file ~/Documents/specs/product-requirements.pdf`
    *   *Note: Supports .pdf and .docx formats.*

*   **`folder <path>`**
    *   Index all supported files in a folder.
    *   Example: `/index folder ~/Documents/project-docs`

### 2. Searching & Managing

*   **`search <query>`**
    *   Search the indexed documentation using semantic similarity.
    *   Example: `/index search "how to configure sso"`

*   **`list`**
    *   List all indexed websites and files.
    *   Example: `/index list`

*   **`remove <id>`**
    *   Remove a source from the index.
    *   Example: `/index remove intersight-appliance`

## How it Works
This command uses the `indexer-docs` skill to:
1.  **Parse** content from URLs (using Playwright for JS rendering) or files.
2.  **Chunk** text into logical sections.
3.  **Embed** sections using a local model (`sentence-transformers`).
4.  **Store** vectors locally in `simulation-data/knowledge/indexed-docs/`.
5.  **Retrieve** relevant sections via cosine similarity.

---

## Task

**Arguments provided:** `{{args}}`

Parse the arguments and execute the appropriate indexing operation:

### 1. Parse Arguments

Determine the subcommand and parameters from the args:
- `docs <url>` → Index a documentation website
- `file <path>` → Index a PDF or Word document
- `folder <path>` → Index all PDFs/Word docs in a folder
- `search <query>` → Search indexed documentation
- `list` → List all indexed sources
- `remove <id>` → Remove a source from the index

### 2. Setup Check (First Time Only)

Before indexing, verify Python libraries are installed:

```bash
python3 -c "from sentence_transformers import SentenceTransformer; import numpy as np; print('OK')" 2>&1
```

If this fails, install with:
```bash
pip install sentence-transformers numpy --break-system-packages
```

For file indexing, also check:
```bash
python3 -c "from pypdf import PdfReader; from docx import Document; print('OK')" 2>&1
```

If needed:
```bash
pip install pypdf python-docx --break-system-packages
```

### 3. Execute Based on Subcommand

**For `docs <url>`:**

1. Create index directory structure:
   ```bash
   mkdir -p simulation-data/knowledge/indexed-docs/sites
   ```

2. Generate a site_id from the URL (e.g., "intersight-saas" from "https://intersight.com/help/saas")

3. Try to find sitemap.xml:
   - Check `{url}/sitemap.xml`
   - If not found, use WebFetch to crawl recursively

4. For each page discovered:
   - Use WebFetch to fetch content
   - Extract title, headings, and main text
   - Split into sections by h2/h3 headings
   - Wait 1 second between fetches

5. Generate embeddings using Python:
   ```python
   from sentence_transformers import SentenceTransformer
   import numpy as np
   import json

   model = SentenceTransformer('all-MiniLM-L6-v2')

   # sections = list of {heading, content, url}
   texts = [f"{s['heading']} {s['content']}" for s in sections]
   embeddings = model.encode(texts, batch_size=32, show_progress_bar=True)

   # Save
   np.save('embeddings.npy', embeddings)
   with open('content.json', 'w') as f:
       json.dump({'pages': pages, 'sections': sections}, f)
   ```

6. Update master index at `simulation-data/knowledge/indexed-docs/index.json`

7. Report results

**For `search <query>`:**

1. Load master index from `simulation-data/knowledge/indexed-docs/index.json`

2. Generate query embedding

3. For each indexed source:
   - Load embeddings.npy
   - Compute cosine similarity
   - Rank results

4. Return top 10 results with URLs and snippets

**For `list`:**

1. Read `simulation-data/knowledge/indexed-docs/index.json`
2. Display all indexed sources with stats

**For `file <path>` and `folder <path>`:**

Similar to docs, but use pypdf/python-docx to extract content from files.

### 4. Implementation

Use a combination of:
- **WebFetch** to fetch web pages
- **Bash** to run Python scripts for embedding generation
- **Read/Write** tools to manage index files

Be thorough and follow the detailed process from the indexer-docs skill documentation.
