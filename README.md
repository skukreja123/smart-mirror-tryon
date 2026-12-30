# Smart mirror try-on

A kiosk for clothing shops. The customer takes one photo, picks clothes with a remote, and sees the clothes on them.

This is Milestone 1: the full flow on a laptop with a webcam. It starts in demo mode, which is free and works offline. Demo mode only pastes a drawing of the garment onto the photo. Real results need one of the AI options below.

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
| Up, Down | Arrow keys | Change between everything, tops and bottoms. Down also picks the sample person on the camera screen |
| OK | Enter or Space | Start, take the photo, try on |
| Back | Esc or Backspace | Go back, or finish |

If your remote sends different keys, add them to `KEYS` in `frontend/src/hooks/useRemoteControl.ts`.

## Turn on the real AI

Set `TRY_ON_PROVIDER` in `backend/.env` to one of these, then restart the backend:

- `huggingface`: free, a few pictures a day, for testing
- `local`: free, runs on this computer's NVIDIA graphics card
- `fashn`: paid FASHN credits

[docs/AI_SETUP.md](docs/AI_SETUP.md) has the steps for each one. Git ignores `.env`, so your keys stay off GitHub.

Going back to a garment already tried in the same visit is instant and is not drawn again.

## Test without a camera

On the camera screen press Down, or click "Use sample person". The app continues as if that person were the customer. In a shop, set `SAMPLE_PERSON=false` in `backend/.env` to hide it.

The photo is the example that comes with [FASHN VTON 1.5](https://github.com/fashn-AI/fashn-vton-1.5) (Apache 2.0). The person is sitting, so demo mode puts the clothes in slightly the wrong place. The real AI finds the body by itself.

## Use your own clothes

1. Put a photo of each garment in `backend/data/images`. One item per photo, plain background, PNG or JPEG.
2. Edit `backend/data/garments.json`. `category` is `top`, `bottom` or `one_piece`.
3. Restart the backend.

The catalogue includes 20 samples with made-up names and prices:

- 10 real photos (`photo-*.png`), for testing the AI. They come from the [Clothing dataset](https://github.com/alexeygrigorev/clothing-dataset-small), which is public domain (CC0). The backgrounds were removed.
- 10 drawings, for testing the screens. The AI has little to work with there.

Replace them all before you show the app to customers.

## Tests

```bash
cd backend && pytest
cd frontend && npm test
```

The tests never call a real AI, so they cost nothing.

## Run it as a kiosk

```bash
cd frontend && npm run build
cd ../backend && uvicorn app.main:create_app --factory
```

The backend now serves everything at http://localhost:8000. Open it full screen with `chrome --kiosk http://localhost:8000`.

Keep the browser and the backend on the same machine. Browsers only allow the camera on `localhost` or HTTPS, and the API has no login.

## Privacy

- The camera stays off until the customer agrees.
- The app keeps photos in memory. The one exception is `huggingface` mode, which writes the photo to a temporary file for the upload and deletes it when the answer arrives. Photos are deleted when the customer finishes, after one minute without a button press, or by the server's own timer if the browser crashes.
- In `demo` and `local` mode the photo never leaves the computer. In `huggingface` and `fashn` mode it is sent to that company. Read their data policy before using this with real customers.

## How the code is organised

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
