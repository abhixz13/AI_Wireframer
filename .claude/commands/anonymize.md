---
description: Redact sensitive information from documents for safe sharing
argument-hint: <file>
---

# Anonymize Command

Scans documents for sensitive information (PII, financial data, entity names) and replaces them with placeholders.

**Use this when:**
- You need to share a document externally (e.g., with a partner or on a public blog).
- You want to use a document as a template but remove specific client details.
- You need to sanitize data for compliance reasons.

## Usage

```
/anonymize [File]
```

**Arguments:**
- **File**: The file to anonymize (absolute path or relative to workspace).

---

## Step 1: Parse Arguments

**Arguments:**
- **File:** The file to anonymize (absolute path or relative to workspace).

**If argument is provided:**
- Use **File** as the input file path.

**If argument is missing:**
- Ask the user: "Which file would you like to anonymize? (Provide the file path)"
- Wait for response before proceeding.

---

## Step 2: Validate Input

1. **Check if file exists:**
   - If file not found, ask: "I couldn't find that file. Please provide a valid file path."
   - Re-prompt until valid file is provided.

2. **Check if anonymization script exists:**
   - Look for `scripts/local_anonymizer.py` in the plugin directory
   - If not found, inform user: "Anonymization script not found. This command requires `scripts/local_anonymizer.py` to be installed."

---

## Step 3: Execute Anonymization

1. **Execute Local Script**:
   - Run `python scripts/local_anonymizer.py [File]`
   - If Python 3 is required, try `python3 scripts/local_anonymizer.py [File]`

2. **Local Processing**: The script uses regex to identify and redact:
   - Emails (replaced with `[EMAIL_REDACTED]`)
   - Phone Numbers (replaced with `[PHONE_REDACTED]`)
   - Financial Figures like $ amounts (replaced with `[AMOUNT_REDACTED]`)
   - IP Addresses (replaced with `[IP_REDACTED]`)
   - Names and PII (replaced with `[NAME_REDACTED]`)

3. **Save Output**: Creates `[filename]_anonymized.md` in the same directory as the original file.

4. **Report completion to user:**
   ```
   ✅ Anonymization complete!

   **Input file:** [original file path]
   **Output saved to:** [full path to anonymized file]

   **Redactions applied:**
   - [X] Email addresses
   - [X] Phone numbers
   - [X] Financial amounts
   - [X] IP addresses
   - [X] Personal names

   ⚠️  **Manual Review Recommended**: Please review the anonymized file to ensure all sensitive information has been properly redacted before sharing externally.
   ```

> [!NOTE]
> **Privacy Safe**: This command runs a local Python script. The content of your file is **NOT** sent to the LLM for processing, ensuring data privacy.

---

## Example Workflow

**Without arguments:**
```
User: /anonymize
Assistant: Which file would you like to anonymize? (Provide the file path)
User: simulation-data/confidential-memo.md
Assistant: [Executes anonymization and reports results]
```

**With arguments:**
```bash
/anonymize simulation-data/confidential-memo.md
```

**Agent Action:**
`run_command("python scripts/local_anonymizer.py simulation-data/confidential-memo.md")`

---

## Requirements

- ✅ PM Thought Partner plugin installed
- ✅ Python 3.x installed
- ✅ `scripts/local_anonymizer.py` script present
