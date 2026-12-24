# Smart mirror try-on

A kiosk for clothing shops. The customer takes one photo, picks clothes with a remote, and sees the clothes on them.

This is Milestone 1: the full flow on a laptop with a webcam. It starts in demo mode, which is free and works offline. Demo mode only pastes a drawing of the garment onto the photo. Real results need a FASHN API key.

## Run it

You need Python 3.12 or newer, Node.js 22 or newer, and a webcam. Use two terminals.

**Terminal 1, backend**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
uvicorn app.main:create_app --factory --reload
```

**Terminal 2, frontend**

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 and allow the camera. Stand far enough back that your whole body is inside the outline.

## Remote control

| Remote | Keyboard | What it does |
|---|---|---|
| Left, Right | Arrow keys | Move along the clothes rail |
| Up, Down | Arrow keys | Change between everything, tops and bottoms |
| OK | Enter or Space | Start, take the photo, try on |
| Back | Esc or Backspace | Go back, or finish |

If your remote sends different keys, add them to `KEYS` in `frontend/src/hooks/useRemoteControl.ts`.

## Turn on the real AI

1. Copy `backend/.env.example` to `backend/.env`.
2. Set `TRY_ON_PROVIDER=fashn` and paste your key after `FASHN_API_KEY=`.
3. Restart the backend.

Each new garment uses one FASHN credit. Going back to a garment already tried in the same visit is free. Git ignores `.env`, so your key stays off GitHub.

## Use your own clothes

1. Put a photo of each garment in `backend/data/images`. One item per photo, plain background, PNG or JPEG.
2. Edit `backend/data/garments.json`. `category` is `top`, `bottom` or `one_piece`.
3. Restart the backend.

The 10 garments and prices included are samples.

## Tests

```bash
cd backend && pytest
cd frontend && npm test
```

The tests never call FASHN, so they never use credits.

## Run it as a kiosk

```bash
cd frontend && npm run build
cd ../backend && uvicorn app.main:create_app --factory
```

The backend now serves everything at http://localhost:8000. Open it full screen with `chrome --kiosk http://localhost:8000`.

Keep the browser and the backend on the same machine. Browsers only allow the camera on `localhost` or HTTPS, and the API has no login.

## Privacy

- The camera stays off until the customer agrees.
- The app keeps photos in memory and never writes them to disk. They are deleted when the customer finishes, after one minute without a button press, or by the server's own timer if the browser crashes.
- With FASHN turned on, the photo is sent to FASHN. Read their data retention policy before using this with real customers.

## How the code is organised

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
