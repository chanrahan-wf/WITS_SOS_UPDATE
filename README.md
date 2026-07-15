# WITS SOS Update Compiler

Compile **WITS Update** sections from SOS Brief Google Docs on a Shared Drive into a single markdown library, then use it in Cursor to brainstorm future writing topics.

## What it does

1. Searches all accessible Shared Drives for Google Docs named `WkXX | WC <date> | Mallow:SOS Brief`
2. Extracts the **WITS Update** section from each document
3. Writes a chronological library to `output/wits-update-library.md`
4. Provides a Cursor prompt template for topic suggestions

## Setup

### 1. Google Cloud project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a project and enable:
   - **Google Drive API**
   - **Google Docs API**
3. Configure the **OAuth consent screen** (Internal or External)
4. Create an **OAuth 2.0 Desktop** client
5. Download the client JSON and save it as:

   ```
   credentials/client_secret.json
   ```

### 2. Install dependencies

```bash
cd ~/Projects/sos-brief-wits
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env
```

Edit `.env` if needed. Defaults work for most setups.

### 4. Authenticate and run

```bash
python main.py list      # OAuth flow on first run; lists matched docs
python main.py compile   # Extract sections and build the library
python main.py suggest   # Show Cursor workflow instructions
```

On first run, a browser window opens for Google OAuth. Your token is cached in `credentials/token.json`.

**Note:** The Google account you authenticate with must have access to the Shared Drive containing the SOS Briefs.

## Cursor workflow

1. Run `python main.py compile` to refresh the library
2. In Cursor chat, attach `@output/wits-update-library.md`
3. Paste the prompt from `prompts/suggest-topics.md`
4. Ask for topic ideas, gaps, or follow-up angles

## Project structure

```
sos-brief-wits/
├── main.py                  # CLI: list, compile, suggest
├── requirements.txt
├── .env.example
├── credentials/             # OAuth secrets (gitignored)
├── output/                  # Generated library (gitignored)
├── prompts/
│   └── suggest-topics.md
└── src/
    ├── auth.py              # Google OAuth2
    ├── config.py            # Settings from .env
    ├── drive_client.py      # Shared Drive search
    ├── docs_parser.py       # WITS Update extraction
    └── compiler.py          # Markdown output
```

## Configuration

| Variable | Default | Purpose |
|----------|---------|---------|
| `GOOGLE_CLIENT_SECRET` | `credentials/client_secret.json` | OAuth client secrets |
| `GOOGLE_TOKEN_PATH` | `credentials/token.json` | Cached OAuth token |
| `SECTION_HEADING` | `WITS Update` | Section to extract |
| `FILENAME_PATTERN` | Built-in regex | Override name filter |
| `OUTPUT_DIR` | `output` | Output directory |

## Commands

| Command | Purpose |
|---------|---------|
| `python main.py list` | List matching docs (dry run) |
| `python main.py compile` | Fetch, extract, write library |
| `python main.py suggest` | Show Cursor workflow |
