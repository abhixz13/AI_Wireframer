# Technical Issues and Resolutions

## Issue #1: Anthropic API Connection Error with Cisco Umbrella Proxy

### Problem
When attempting to run the prototype builder with Anthropic Claude models, the application failed with:
```
💥 An error occurred: Connection error.
```

Detailed error from API test:
```python
anthropic.APIConnectionError: Connection error.
```

### Root Cause
The corporate network uses **Cisco Umbrella** as a security proxy that performs SSL/TLS interception. When the Anthropic SDK attempted to connect to `api.anthropic.com`, the connection was being intercepted and redirected:
```
HTTP/1.1 307 Temporary Redirect
Server: Cisco Umbrella
```

The SSL certificate presented by Cisco Umbrella was not trusted by the Python environment, causing certificate verification to fail.

### Initial Investigation
- Confirmed API keys were valid
- Verified network connectivity to Anthropic API endpoint
- Discovered Cisco Umbrella proxy interception via `curl -I https://api.anthropic.com`
- Located Cisco Umbrella Root CA certificate in macOS System Keychain

### Attempted Solutions (Did Not Work)
1. **Exporting Cisco certificate to PEM file**: Exported from System Keychain but providing just the Cisco cert alone wasn't sufficient
2. **Appending to certifi bundle**: Added Cisco cert to Python's certifi package but still failed
3. **Environment variables**: Tried `SSL_CERT_FILE`, `REQUESTS_CA_BUNDLE`, and `HTTPX_SSL_VERIFY` but certificate chain was incomplete

### Resolution: Model Migration to OpenAI
Since the Cisco certificate trust issue was blocking Anthropic API access, the decision was made to migrate all models from Anthropic to OpenAI, as OpenAI APIs were already working on the system (evidenced by functioning Codex).

**Model Replacements:**
- Planning Agent: `claude-3-5-haiku-20241022` → `gpt-4o-mini`
- Code Generator: `claude-3-5-sonnet-20241022` → `gpt-4o`
- Component Design: `claude-3-5-haiku-20241022` → `gpt-4o-mini`
- Vision Primary: `claude-3.5-sonnet` → `gpt-4o`
- Vision Secondary: `gemini-2.0-flash` (kept for ensemble approach)

**Files Modified:**
- `agents/planning/agent.py:30`
- `agents/code_generator/agent.py:22`
- `agents/component_design/agent.py:15`
- `core/config.py:23-34`
- `.env` and `.env.example`

---

## Issue #2: OpenAI API Key Not Recognized

### Problem
After migrating to OpenAI models, the application failed to start with:
```python
openai.OpenAIError: The api_key client option must be set either by passing api_key
to the client or by setting the OPENAI_API_KEY environment variable
```

### Root Cause
The `.env` file was being loaded by `core/config.py`, but this happened **after** the agent modules were imported and tried to instantiate OpenAI clients. Python's import system executes module-level code immediately, before `core.config` could load the environment variables.

### Attempted Solutions (Did Not Work)
1. **Passing `api_key` parameter**: `OpenAIModel("gpt-4o-mini", api_key=config.OPENAI_API_KEY)` failed because `OpenAIModel.__init__()` doesn't accept an `api_key` parameter
2. **Quoted values in .env**: Removed quotes from environment variable values but issue persisted

### Resolution
Added explicit `.env` loading at the very beginning of `main.py`, **before** any agent imports:

```python
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables BEFORE importing any agents
env_path = Path(__file__).parent / ".env"
if env_path.exists():
    load_dotenv(env_path)

# Now safe to import agents
from agents.orchestrator.agent import run_orchestrator
```

**File Modified:** `main.py:9-12`

---

## Issue #3: SSL Certificate Verification Failed with OpenAI API

### Problem
Even after migrating to OpenAI and fixing the API key loading, API calls still failed with:
```python
httpx.ConnectError: [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed:
unable to get local issuer certificate (_ssl.c:1077)
```

This was confusing because OpenAI APIs (including Codex) were known to work on the same system.

### Root Cause Discovery
The actual issue was **Python 3.14.0** in the virtual environment. Python 3.14 is a very recent release (January 2025) and uses a different SSL certificate path:

```
SSL version: OpenSSL 3.6.0 1 Oct 2025
Cert file: /opt/homebrew/etc/openssl@3/cert.pem -> ../ca-certificates/cert.pem
```

The Cisco Umbrella Root CA certificate was **not present** in this bundle (`/opt/homebrew/etc/ca-certificates/cert.pem`), whereas it was likely configured in older Python installations used by other tools like Codex.

### Investigation Steps
1. Checked SSL configuration: `python -c "import ssl; print(ssl.get_default_verify_paths())"`
2. Verified certificate bundle location: `/opt/homebrew/etc/openssl@3/cert.pem`
3. Confirmed Cisco cert was missing: `grep -i "Cisco Umbrella" /opt/homebrew/etc/ca-certificates/cert.pem` returned nothing
4. Tested with explicit environment variable: Confirmed SSL_CERT_FILE pointing to combined bundle worked

### Resolution
Created a combined CA bundle that includes both system certificates and the Cisco Umbrella certificate:

```bash
cat /opt/homebrew/etc/ca-certificates/cert.pem cisco_umbrella_ca.pem > combined_ca_bundle.pem
```

Then configured the application to use this bundle via environment variables in `.env`:

```bash
SSL_CERT_FILE=/Users/abhijeetsinghx2/untitled folder/combined_ca_bundle.pem
REQUESTS_CA_BUNDLE=/Users/abhijeetsinghx2/untitled folder/combined_ca_bundle.pem
```

**Files Created:**
- `cisco_umbrella_ca.pem` - Exported Cisco Root CA from System Keychain
- `combined_ca_bundle.pem` - System CAs + Cisco CA

**Files Modified:**
- `.env:25-26`

### Verification
```python
export SSL_CERT_FILE="/path/to/combined_ca_bundle.pem"
python -c "from openai import OpenAI; client = OpenAI(); print(client.chat.completions.create(...))"
# ✅ SUCCESS: Hello! How can I...
```

---

## Summary

The root cause of all connection issues was the **Cisco Umbrella corporate proxy** performing SSL/TLS interception combined with **Python 3.14.0's new SSL certificate bundle location** that didn't include the Cisco certificate.

**Final Solution Stack:**
1. Migrated from Anthropic → OpenAI models
2. Fixed environment variable loading order in `main.py`
3. Created combined CA bundle with Cisco Umbrella certificate
4. Configured SSL environment variables to use the combined bundle

**Test Results:**
- ✅ API configuration validation passes
- ✅ OpenAI API calls succeed
- ✅ Application starts and generates preview HTML
- ✅ Interactive refinement loop works (requires manual input)

## Related Files
- `main.py` - Environment loading order fix
- `agents/planning/agent.py` - Model migration
- `agents/code_generator/agent.py` - Model migration
- `agents/component_design/agent.py` - Model migration
- `core/config.py` - Configuration updates
- `.env` - API keys and SSL configuration
- `combined_ca_bundle.pem` - SSL certificate bundle
- `cisco_umbrella_ca.pem` - Cisco Root CA certificate
