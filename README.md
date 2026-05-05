# Legal Document Converter — Setup Guide

DOCX &#8594; PDF and PDF &#8594; DOCX converter optimised for legal documents. FastAPI backend + React frontend.

---

## Prerequisites

| Tool    | Version   | Download                                       |
| ------- | --------- | ---------------------------------------------- |
| Python  | 3.11      | https://www.python.org/downloads/              |
| Node.js | 18+ (LTS) | https://nodejs.org/en/download                 |
| Docker  | latest    | https://www.docker.com/products/docker-desktop |

> **Windows users:** Make sure Python and Node are added to your `PATH` during installation.

---

## 1. PostgreSQL Database (Docker Sidecar)

You don't need a local Postgres installation — the included `docker-compose.yml` spins one up automatically.

### Start the database

```bash
docker compose up -d postgres
```

> The `init.sql` schema is mounted into `/docker-entrypoint-initdb.d/`, so Postgres auto-runs it on first start. Data is persisted in a Docker volume (`pgdata`).

### Verify it's running

```bash
docker compose ps
```

### Stop the database

```bash
docker compose down
```

> **If you already have Postgres installed locally**, you can skip Docker and run `psql -d pdfconverter -f init.sql` directly. Make sure `DATABASE_URL` in your `.env` points to your local server.

---

## 2. Backend Setup

### Create virtual environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### Install Python dependencies

```bash
pip install -r requirements.txt
```

> **Note for Windows:** WeasyPrint requires GTK3 (Cairo, Pango). If `pip install` fails, download and run the GTK installer first:
>
> - https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer/releases
> - After installation, add `C:\Program Files\GTK3-Runtime\bin` (or wherever you installed it) to your system `PATH`, then restart your terminal.

### Configure database URL

The default `docker-compose.yml` uses `postgres/postgres@localhost:5432/pdfconverter`, which already matches the backend default. If you used Docker as shown above, **no extra config is needed**.

Option A — `.env` file (easiest if you changed credentials):

```bash
cp .env.example .env
# edit .env with your DATABASE_URL
```

Option B — environment variable:

```bash
# Windows PowerShell
$env:DATABASE_URL="postgresql://postgres:postgres@localhost:5432/pdfconverter"

# Windows CMD
set DATABASE_URL=postgresql://postgres:postgres@localhost:5432/pdfconverter

# macOS / Linux
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/pdfconverter"
```

Option C — edit `backend/config.py` directly:

```python
db_url: str = "postgresql://postgres:postgres@localhost:5432/pdfconverter"
```

### Run the server

```bash
uvicorn backend.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`. Test it:

```bash
curl http://localhost:8000/docs   # Swagger UI
```

---

## 3. Frontend Setup

Open a **new terminal** (backend must still be running):

```bash
cd frontend
npm install
npm run dev
```

The frontend will open at `http://localhost:5173` and automatically proxies API calls to `http://localhost:8000` via the Vite config.

---

## 4. Verify Everything Works

1. Open `http://localhost:5173` in your browser.
2. Choose a conversion mode (DOCX &#8594; PDF or PDF &#8594; DOCX).
3. Drop or click to upload a `.docx` or `.pdf` file.
4. Click **Convert**.
5. If warnings appear (e.g., SmartArt dropped), a yellow toast shows. If successful, a green toast appears and a download card is shown.
6. Visit **History** to see past conversions and download previous outputs.

---

## Troubleshooting

### "cannot import name 'pool' from 'psycopg2'"

Install the binary package (already in `requirements.txt` as `psycopg2-binary`). If it still fails:

```bash
pip uninstall psycopg2 psycopg2-binary
pip install psycopg2-binary
```

### WeasyPrint / OSError: no library called "cairo-2" was found

GTK3 runtime is missing. Install the GTK-for-Windows runtime linked above and restart your terminal.

### "Connection refused" or database errors

Double-check that PostgreSQL is running and `DATABASE_URL` is correct (default port is `5432`).

### Frontend proxy not working

The Vite dev server proxies `/api` to port `8000`. If the backend is on a different port, edit `frontend/vite.config.js`.

### pypdf / pdf2docx import errors

These should install cleanly with pip. If not, upgrade pip first:

```bash
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

---

## Project Layout

```
pdf-converter-2/
├── backend/
│   ├── main.py              # FastAPI app, CORS, exception handlers
│   ├── config.py            # Settings, dirs, limits
│   ├── database.py          # psycopg2 connection pool
│   ├── security.py          # Validation, sanitisation, guards
│   ├── routers/
│   │   ├── files.py         # Upload, list, delete
│   │   ├── convert.py       # DOCX→PDF, PDF→DOCX endpoints
│   │   └── jobs.py          # Job history, download output
│   └── services/
│       ├── file_service.py  # DB + disk file operations
│       ├── docx_to_pdf.py   # mammoth → WeasyPrint pipeline
│       └── pdf_to_docx.py   # pdf2docx pipeline
├── frontend/
│   ├── index.html
│   ├── vite.config.js
│   ├── package.json
│   └── src/
│       ├── main.jsx
│       ├── App.jsx
│       ├── api.js           # Fetch wrapper
│       ├── toast.js         # Imperative toast singleton
│       ├── styles.css
│       ├── pages/
│       │   ├── ConvertPage.jsx
│       │   └── JobsPage.jsx
│       └── components/
│           ├── FileDropzone.jsx
│           ├── ModeToggle.jsx
│           ├── ConversionResult.jsx
│           └── Toast.jsx
├── uploads/                 # Input files (auto-created)
├── outputs/                 # Converted files (auto-created)
├── init.sql                 # PostgreSQL schema
└── requirements.txt
```

---

## API Endpoints

| Method | Path                          | Description                                 |
| ------ | ----------------------------- | ------------------------------------------- |
| POST   | `/api/files/upload`           | Multipart upload (.docx or .pdf, max 50 MB) |
| GET    | `/api/files`                  | List uploaded files                         |
| DELETE | `/api/files/{file_id}`        | Delete file row + disk file                 |
| POST   | `/api/convert/docx-to-pdf`    | Convert DOCX to PDF                         |
| POST   | `/api/convert/pdf-to-docx`    | Convert PDF to DOCX                         |
| GET    | `/api/jobs`                   | Paginated job history                       |
| GET    | `/api/jobs/{job_id}`          | Job detail                                  |
| GET    | `/api/jobs/{job_id}/download` | Download converted file                     |

---

## Security Features

- **Magic-byte validation** — DOCX must start with `PK`, PDF with `%PDF-`
- **Filename sanitisation** — stored names are UUIDs; original names never touch the filesystem
- **Path-traversal guard** — every resolved path is checked against the base directory
- **MIME whitelist** — only `application/pdf` and `application/vnd.openxmlformats-officedocument.wordprocessingml.document`
- **File-size cap** — 50 MB max
- **Encrypted PDF rejection** — HTTP 422 if `PdfReader.is_encrypted`
- **PDF JavaScript stripping** — `/AA`, `/JS`, `/JavaScript` removed from all pages before processing
- **Output isolation** — downloads query the database for the stored filename; never guessed from `job_id`
