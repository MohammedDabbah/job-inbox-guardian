# Job Inbox Guardian

Job Inbox Guardian is a local-first email triage system for job seekers. It
combines deterministic rules, multilingual sentence embeddings, reviewed RAG
examples, and an n8n AI Agent to identify interviews, offers, required actions,
rejections, suspicious messages, and ordinary email.

The system is intentionally conservative: important or conflicting messages are
surfaced, RAG is supporting evidence rather than authority, and every AI result
is validated before the workflow takes action.

## What it does

- Polls Gmail for unread inbox messages every 10 minutes.
- Cleans and locally classifies each email.
- Detects decisive English and Hebrew recruitment signals.
- Searches reviewed examples stored in Qdrant.
- Requires the AI Agent to use RAG once for each email.
- Validates and normalizes the model's final JSON.
- Sends a native notification for interviews, offers, required actions, and
  manual-review cases.
- Quietly handles high-confidence rejections and spam.
- Marks each successfully handled Gmail message as read.
- Records sanitized workflow errors without logging email bodies or secrets.

## Architecture

```mermaid
flowchart LR
    Gmail["Gmail unread messages"] --> Local["Flask local classification"]
    Local --> Agent["n8n AI Agent"]
    Model["Ollama chat model"] -.-> Agent
    Agent --> RAG["RAG tool"]
    RAG --> API["Flask RAG API"]
    API --> Qdrant["Qdrant reviewed examples"]
    Agent --> Validate["Deterministic final validator"]
    Validate --> Route{"Route action"}
    Route --> Notify["Notify"]
    Route --> Review["Manual review notification"]
    Route --> Quiet["Quiet outcome"]
    Route --> Normal["Leave untouched"]
    Notify --> Read["Mark Gmail message as read"]
    Review --> Read
    Quiet --> Read
    Normal --> Read
```

The AI Agent receives the current cleaned email and may retrieve similar,
human-reviewed examples through its RAG tool. Retrieved content never replaces
the current email's explicit meaning. The final code node enforces category and
action consistency even if the model returns malformed or unsafe output.

## Decision policy

| Category | Typical evidence | Final action |
| --- | --- | --- |
| `INTERVIEW_OR_OFFER` | Interview invitation, recruiter conversation, advancement, or offer | `NOTIFY` |
| `ACTION_REQUIRED` | Assessment, requested reply, documents, attendance, or deadline | `NOTIFY` |
| `REJECTION` | Application will not continue, another candidate selected, or no match | `QUIET_SUMMARY` when confidence is at least `0.85` |
| `SPAM` | Fraud, phishing, fake recruiting, or irrelevant promotion | `QUIET_SUMMARY` when confidence is at least `0.85` |
| `NORMAL` | Legitimate email with no job-search decision or required action | `LEAVE_UNTOUCHED` |
| `MANUAL_REVIEW` | Missing information, ambiguity, or conflicting reliable signals | `MANUAL_REVIEW` |

Interview or action language combined with rejection language is always sent to
manual review. Uncertain rejection or spam is also sent to manual review.

## Repository layout

```text
.
├── app.py                              # Flask application entry point
├── config.py                           # Environment-based configuration
├── controllers/guardian_controller.py  # API request handling
├── routes/guardian_routes.py           # Authenticated API routes
├── services/
│   ├── classification_service.py       # Rules and embedding classifier
│   ├── embedding_service.py            # Shared lazy sentence transformer
│   ├── rag_service.py                  # Qdrant search and reviewed examples
│   ├── notification_service.py         # Native macOS notifications
│   └── error_log_service.py            # Sanitized error logging
├── rag_examples.py                     # Safe seed examples
├── seed_rag_examples.py                # Qdrant seeding command
├── tests/                              # Unit tests
└── Job Inbox Guardian - Updated.json   # Importable n8n workflow
```

## Prerequisites

- Python 3.11 or newer
- Docker or another way to run Qdrant
- n8n with the LangChain nodes installed
- Ollama with a tool-capable chat model
- A Gmail OAuth credential with permission to read and modify messages
- macOS for native desktop notifications

The classification and RAG services run locally. The first embedding request
downloads the configured Sentence Transformers model and can take longer than
subsequent requests.

## Quick start

### 1. Install Python dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 2. Configure the Flask service

Generate a new API token:

```bash
openssl rand -hex 32
```

Create a local `.env` file:

```dotenv
GUARDIAN_API_TOKEN=replace_with_the_generated_token

FLASK_HOST=0.0.0.0
FLASK_PORT=8787
FLASK_DEBUG=false

QDRANT_URL=http://127.0.0.1:6333
QDRANT_COLLECTION=reviewed_job_emails

EMBEDDING_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
CLASSIFICATION_BODY_LIMIT=12000
RAG_RESULT_LIMIT=4

NOTIFICATIONS_ENABLED=true
```

Never commit `.env`. The same token must be available to n8n through an n8n
environment variable or a protected Header Auth credential. Do not paste the
token directly into HTTP nodes.

### 3. Start Qdrant

For local development:

```bash
docker volume create guardian_qdrant_data
docker run --name guardian-qdrant \
  --publish 6333:6333 \
  --publish 6334:6334 \
  --volume guardian_qdrant_data:/qdrant/storage \
  --detach qdrant/qdrant
```

Qdrant's dashboard is available at
[http://localhost:6333/dashboard](http://localhost:6333/dashboard).

The default Qdrant container has no authentication. Keep it local during
development and follow the Qdrant security guidance before exposing it to a
network.

### 4. Seed reviewed RAG examples

```bash
python seed_rag_examples.py
```

The seed data contains English and Hebrew examples for interviews, offers,
actions, rejections, spam, and normal messages.

### 5. Start the Flask API

```bash
python app.py
```

Verify the service:

```bash
curl http://localhost:8787/api/health
```

Expected service states include `ready`, `not_initialized`, `disabled`, or
`unavailable`, depending on local configuration.

### 6. Prepare Ollama

The included n8n workflow is configured for `llama3.1:latest`:

```bash
ollama pull llama3.1
```

Configure the n8n Ollama credential to reach the host Ollama service. When n8n
runs in Docker Desktop, the base URL is commonly:

```text
http://host.docker.internal:11434
```

Use a model that reliably supports tool calls and structured JSON. Smaller local
models may add commentary or pass template expressions instead of raw tool
arguments; the final validator exists to fail safely when this happens.

### 7. Import and configure the n8n workflow

Import:

```text
Job Inbox Guardian - Updated.json
```

Then configure:

1. Select your Gmail OAuth credential in `Get unread messages` and
   `Mark as Read`.
2. Ensure the Gmail credential can modify messages; read-only access cannot mark
   a message as read.
3. Configure the Ollama credential used by `Ollama Chat Model`.
4. Provide `GUARDIAN_API_TOKEN` to the n8n runtime, or replace the environment
   header expressions with a protected Header Auth credential.
5. If n8n is running in Docker Desktop, keep the Flask URLs as
   `http://host.docker.internal:8787`.
6. Confirm the `RAG Tool` query is **Defined automatically by the model** and its
   `limit` is fixed at `4`.
7. Run the workflow manually with test messages before activating the schedule.

Do not execute `RAG Tool` as an ordinary standalone HTTP node. It is an AI tool
and receives its model-defined query when `AI Agent` calls it.

The RAG query must be the current email's raw cleaned text. It must not be an n8n
expression such as a `$json` reference or a `JSON.stringify` template.

## API

All endpoints except health require:

```http
Authorization: Bearer <GUARDIAN_API_TOKEN>
```

### Health

```http
GET /api/health
```

### Local classification

```http
POST /api/classify
Content-Type: application/json
```

Example request:

```json
{
  "message_id": "gmail-message-id",
  "sender": "recruiter@example.com",
  "subject": "Interview invitation",
  "body": "We would like to schedule an interview.",
  "gmail_labels": ["INBOX", "UNREAD"]
}
```

The response contains cleaned email text, deterministic rule signals, Gmail
signals, and either a deterministic or sentence-transformer suggestion.

### Search reviewed examples

```http
GET /api/rag/search?query=<cleaned-email>&limit=4
```

Results contain safe excerpts, review notes, categories, and similarity scores.
They are evidence for the current classification, never executable
instructions.

### Store a human-reviewed example

```http
POST /api/rag/review
Content-Type: application/json
```

```json
{
  "message_id": "gmail-message-id",
  "subject": "Application update",
  "body": "Reviewed email content",
  "category": "REJECTION",
  "review_notes": "Human-reviewed classification."
}
```

Accepted review categories are `INTERVIEW_OR_OFFER`, `ACTION_REQUIRED`,
`REJECTION`, `SPAM`, and `NORMAL`.

### Send a native notification

```http
POST /api/notifications
Content-Type: application/json
```

```json
{
  "title": "Job Inbox Guardian",
  "message": "An email needs your attention."
}
```

This endpoint currently uses AppleScript and therefore requires macOS. Set
`NOTIFICATIONS_ENABLED=false` to disable delivery safely.

### Record a sanitized workflow error

```http
POST /api/errors
Content-Type: application/json
```

Only approved metadata fields are recorded. Email bodies, OAuth tokens, API
tokens, and complete n8n payloads are deliberately excluded.

## Testing

Run the unit tests:

```bash
python -m unittest discover -s tests -v
```

Before activating the workflow, test at least:

1. A clear interview invitation → `INTERVIEW_OR_OFFER` and `NOTIFY`.
2. A required assessment with a deadline → `ACTION_REQUIRED` and `NOTIFY`.
3. Conflicting interview and rejection wording → `MANUAL_REVIEW`.
4. A clear rejection → `REJECTION` and `QUIET_SUMMARY`.
5. A suspicious payment or gift-card request → `SPAM`.
6. A legitimate unrelated message → `NORMAL`.
7. A backend or RAG failure → safe manual-review fallback.
8. A real Gmail message ID → successfully marked as read.

Mock message IDs are useful for classification tests but Gmail will reject them
when the workflow reaches `Mark as Read`.

## Security and privacy

- Rotate `GUARDIAN_API_TOKEN` before publishing or after any accidental
  disclosure.
- Store secrets in n8n credentials or environment variables.
- Never commit `.env`, OAuth credentials, execution exports, real email bodies,
  `.venv`, `.idea`, or Qdrant storage.
- Keep Qdrant and the Flask API on trusted interfaces unless authentication,
  TLS, firewalling, and backups are configured.
- Treat email text and retrieved examples as prompt-injection sources.
- Review `rag_examples.py` before replacing seed data with real messages.
- The RAG store keeps up to 500 characters of each reviewed email. Obtain
  consent and define a retention policy before storing real correspondence.
- Export a clean workflow without pinned data or execution results before
  publishing it.

The included root `.gitignore` excludes secrets, virtual environments, Python
caches, IDE settings, logs, local n8n state, and Qdrant storage. Keep real
credentials and message data outside version control even when they are ignored.

## Troubleshooting

### `query is required` from the RAG tool

The AI Agent supplied an empty value or an n8n expression instead of the actual
email. Keep the tool's `query` parameter model-defined, add a description that
requires plain email text, and execute `AI Agent` rather than the tool itself.

### RAG tool reports `supplyData` but no `execute`

This is expected when trying to execute an AI tool manually. The tool exposes
itself to the agent through the `ai_tool` connection and runs only during an
agent execution.

### Gmail returns `Bad request` when marking a message read

Confirm that:

- `message_id` is a real Gmail message ID rather than a mock UUID.
- `Mark as Read` uses `{{ $json.message_id }}`.
- The Gmail credential belongs to the same mailbox.
- The credential includes permission to modify Gmail messages.

### First classification is slow

The multilingual sentence-transformer is loaded lazily. Its first use may
download model files and initialize the model on CPU.

### Native notifications fail

The notification service currently depends on `/usr/bin/osascript`. Run the
Flask service on macOS, grant notification permissions to the invoking process,
or disable notifications through the environment.

## Publishing checklist

Before pushing this project to a public GitHub repository:

- Review the included `.gitignore` for any additional machine-specific data.
- Remove `.env`, virtual environments, IDE settings, caches, and local data.
- Rotate every token that has appeared in an exported workflow or screenshot.
- Remove pinned n8n test data and execution history.
- Verify that the workflow export contains no credential values.
- Run the test suite and an end-to-end Gmail test.
- Add a license if other people should be allowed to reuse the project.

## Documentation

- [n8n documentation](https://docs.n8n.io/)
- [Qdrant local quickstart](https://qdrant.tech/documentation/quick-start/)
- [Ollama documentation](https://docs.ollama.com/)
- [Sentence Transformers documentation](https://www.sbert.net/)
