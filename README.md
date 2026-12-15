# Hidayah 2.0

An Islamic companion app with an AI that answers only from retrieved Quran and
Hadith sources. Built with React Native and Expo, and a Python/FastAPI backend.
My final year project for the BSc in Software Engineering at KUST.

**Live demo:** [huzaifaharis.netlify.app/apps/hidayah](https://huzaifaharis.netlify.app/apps/hidayah/)
(guest mode: the full reading experience; the AI assistant runs on its own
Python server, which isn't hosted for the demo).

<p>
  <img src="docs/screenshots/home.png" width="180" alt="Home: ayah of the day">
  <img src="docs/screenshots/surah.png" width="180" alt="Surah reader with recitation">
  <img src="docs/screenshots/hadith.png" width="180" alt="Hadith library">
  <img src="docs/screenshots/tracker.png" width="180" alt="Habit tracker">
  <img src="docs/screenshots/ask.png" width="180" alt="Ask Hidayah">
</p>

## How the AI answers

One rule: no source, no answer.

1. **Tone.** A pretrained emotion model (`j-hartmann/emotion-english-distilroberta-base`)
   reads the message so the reply can open gently.
2. **Routing.** Only a complete greeting may skip retrieval. Everything else,
   including personal statements, goes through the sources.
3. **Query rewriting.** The language model turns Roman Urdu, transliteration and
   typos into a clear English search query.
4. **Retrieval.** `all-MiniLM-L6-v2` embeddings and an exact FAISS index
   (`IndexFlatL2`) over 18,265 records: Quran, five major Hadith collections,
   Hisnul Muslim and Fiqh us-Sunnah.
5. **Grounded answer.** A hosted language model writes the answer from the
   retrieved records only. Sources get stable `[S1]` IDs, and evidence quotes are
   copied from the stored text, not generated.
6. **No evidence, no improvising.** If nothing relevant is retrieved, the server
   asks the user to clarify. It gives no fatwas or rulings.

Regression tests cover routing and citations (`backend/test_rag_policy.py`).
The full write-up, measurements and limitations are in
[the project and ML evidence audit](docs/HIDAYAH_PROJECT_AND_ML_EVIDENCE.md). In
short: the models are pretrained, not trained or fine-tuned here, and there is no
labelled accuracy evaluation yet.

## Features

- Complete offline Quran: 114 surahs / 6,236 ayahs in Uthmani Arabic,
  Jalandhry Urdu, and Sahih International English.
- Ten Hadith collections, chapter browsing, numbered search, and translations
  where the provider supplies them. Counts reflect available digital text.
- Streamed recitation, city-based prayer times, and Qibla calculation.
- Saved personal prayers, Tasbih counts, checklists, reflections, and AI replies.

See [feature coverage and limitations](docs/FEATURE_AUDIT.md) and
[account-screen verification](docs/HIDAYAH_2_AUTH.md). Notifications, direct voice
transcription, and the other design-only features listed there are unfinished.

## Versions

- **2.0:** `main`.
- **1.0:** the `v1.0.0` tag.

## Run locally on Windows

Install Node.js/npm, Python, and PostgreSQL. The frontend dependency versions are
recorded in `package-lock.json`; backend dependencies are in
`backend/requirements.txt`.

```powershell
git clone https://github.com/sourceHarris/hidayah.git
cd hidayah
npm.cmd ci
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r backend\requirements.txt
Copy-Item backend\.env.example backend\.env
```

Configure `backend/.env` with a reachable PostgreSQL database and your own
AI-provider key. Do not commit this file. Then start the app and API:

```powershell
npm.cmd run dev:all
```

Preview: `http://localhost:8081`. API health: `http://127.0.0.1:8000/`.
The backend builds its retrieval index and loads models before accepting login
and chat requests; initial startup can take several minutes. Logs are written
under the ignored `exports/runtime/` directory.

On other platforms, start the backend from `backend/` with
`python -m uvicorn main:app --host 127.0.0.1 --port 8000`, then run `npm run dev`.
For a phone or hosted frontend, set `EXPO_PUBLIC_API_URL` to the backend URL
reachable from that device. The Windows launcher binds the API to localhost.
Separate deployments need deliberate backend/database configuration; Git branches
do not isolate shared services.

## Checks

```powershell
npm.cmd run typecheck
npm.cmd run lint
npm.cmd run verify:library
npm.cmd run verify:tracking
```

Browser checks require Chrome and a fresh web export:

```powershell
npx.cmd expo export --platform web --output-dir exports/hidayah-v2-web
npm.cmd run verify:auth
npm.cmd run verify:features
npm.cmd run verify:stitch
```

The browser harnesses use isolated profiles and documented fixtures. Generated
screenshots, browser profiles, builds, virtual environments, credentials, and
local design/tooling exports are excluded from Git. Native compilation and
browser checks do not establish behavior on a physical phone.

## Guest demo build

For a web demo without the backend, set `EXPO_PUBLIC_DEMO_MODE=1`: the login
screen is replaced by a local guest session, and the chat explains that the AI
server isn't running. `EXPO_BASE_URL` serves the build from a sub-path:

```bash
EXPO_PUBLIC_DEMO_MODE=1 EXPO_BASE_URL=/apps/hidayah npx expo export --platform web
```

Scripture sources and bundled-font licenses are documented in
[the data notes](assets/data/README.md) and `assets/fonts/`.
