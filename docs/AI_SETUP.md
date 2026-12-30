# Set up the AI

Choose one with `TRY_ON_PROVIDER` in `backend/.env`. If you have no `.env` yet, copy `.env.example`.

| Setting | Real AI | Cost | Needs | Good for |
|---|---|---|---|---|
| `demo` | No, pastes a drawing | Free | Nothing | Testing the buttons |
| `huggingface` | Yes | Free, a few pictures a day | Internet | Testing the quality |
| `local` | Yes | Free, no daily limit | NVIDIA card, about 8 GB of memory | A real shop |
| `fashn` | Yes | Paid credits | Internet, API key | A shop without a graphics card |

`huggingface` and `local` use the same model, FASHN VTON 1.5. It is already trained.

The commands below are for Windows Command Prompt, run from the `backend` folder.

## Hugging Face

1. Install the new package:

   ```bat
   .venv\Scripts\python -m pip install -r requirements.txt
   ```

2. In `.env` set `TRY_ON_PROVIDER=huggingface`.
3. Optional: create a free account at https://huggingface.co, make a Read token at https://huggingface.co/settings/tokens, and put it after `HUGGINGFACE_TOKEN=`. This gives more free pictures a day.
4. Restart the backend.

The first picture is the slowest. If the app says the AI is busy, the free time is used up or many people are waiting.

Photos are sent to Hugging Face, so use this only with people who agreed to that.

## Your own graphics card

1. Check the card with `nvidia-smi`. It should list an NVIDIA card with about 8 GB of memory (8192 MiB) or more.
2. Install PyTorch for NVIDIA cards. The plain `pip install torch` on Windows has no graphics card support.

   ```bat
   .venv\Scripts\python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
   ```

   If pip finds no version, get the current command from https://pytorch.org/get-started/locally.

3. Install the model's code, then download the model (about 2 GB):

   ```bat
   .venv\Scripts\python -m pip install -r requirements.txt -r requirements-local-ai.txt
   .venv\Scripts\python scripts\download_weights.py
   ```

4. In `.env` set `TRY_ON_PROVIDER=local` and restart the backend. Starting takes longer now, because the model is loaded first.

If it is slow, set `LOCAL_STEPS=20`.

## Garment photos

For a first test, pick one of the 10 real photos at the start of the rail. The other samples are drawings, so the AI has little to work with. For your own garments, use: one garment, laid flat or hung up, plain background, nobody wearing it.

## Licence, if you sell this

The try-on model is Apache 2.0, which allows commercial use. FASHN's own code also loads a "human parser" whose weights are under a non-commercial NVIDIA licence. In `local` mode we never download or run those weights (see `SkippedHumanParser` in `local_provider.py`). The model ignores the parser's answer with the settings we use, so results are the same.

This only holds for garments photographed without a person. Do not change `garment_photo_type` or `segmentation_free` in that file.

This is not legal advice. Have a lawyer check the licences before you sell.
