# Architecture

## The big picture

```mermaid
flowchart LR
    Remote -->|key presses| Frontend[React kiosk]
    Camera -->|photo| Frontend
    Frontend -->|/api| Backend[FastAPI]
    Backend --> Catalogue[(garments.json)]
    Backend --> Provider{Try-on provider}
    Provider --> Demo
    Provider --> HF[Hugging Face]
    Provider --> GPU[Own graphics card]
    Provider --> FASHN[FASHN API]
```

The frontend never talks to the AI, because that would expose the API key.

## Backend

Requests go down through the layers. Each layer has one job.

| Folder | Job |
|---|---|
| `app/api` | Translate HTTP to and from Python. No business rules. |
| `app/services` | The use cases: start a session, try on a garment, end a session. |
| `app/domain` | Garments, sessions, errors, and the interfaces (`ports.py`). Knows nothing about HTTP, files or AI companies. |
| `app/infrastructure` | The real implementations: JSON file, memory, AI providers. |
| `app/core` | Settings. |
| `app/main.py` | Connects the pieces. |

Start reading at `services/fitting_service.py`. It is short and shows what the product does.

### Patterns, and why they are here

| Pattern | Where | What it gives you |
|---|---|---|
| Strategy | `infrastructure/try_on` | Swap demo, Hugging Face, your own graphics card or FASHN with one setting |
| Factory | `try_on/factory.py` | One place decides which provider is used |
| Repository | `json_garment_repository.py` | Move to PostgreSQL without changing the business rules |
| Dependency injection | `main.py` | Tests use a fake AI, so they are fast and free |

## Frontend

| Folder | Job |
|---|---|
| `src/app` | Which screen is showing. `kioskMachine.ts` lists the screens and the allowed moves. |
| `src/features` | One folder per screen, with everything only that screen needs. |
| `src/hooks` | Shared behaviour: remote, idle timer, catalogue. |
| `src/components` | Shared visuals: curtain, buttons. |
| `src/api` | The only code that calls the backend. |

```mermaid
stateDiagram-v2
    [*] --> welcome
    welcome --> consent: OK
    consent --> capture: agree
    capture --> fitting: photo accepted
    consent --> welcome: exit
    capture --> welcome: exit
    fitting --> welcome: finish
```

State changes live in plain functions (`kioskMachine.ts`, `fittingState.ts`), so they can be tested without a browser.

## One try-on, step by step

1. The customer presses OK. `FittingScreen` closes the curtain and calls `POST /api/sessions/{id}/try-ons`.
2. `FittingService` checks whether this garment was already drawn in this session. If so, it returns that picture for free.
3. Otherwise it checks the session limit and asks the provider for a picture.
4. The picture is kept in the session and sent back. The curtain opens.

## Common changes

**Add another AI.** Write a class with a `name` and a `generate` method (see `TryOnProvider` in `ports.py`). Add it to `factory.py` and to the setting in `config.py`. If it sends photos to another company, update `PHOTO_NOTICE` in `ConsentScreen.tsx`.

**Move the catalogue to PostgreSQL.** Write a class with the methods of `GarmentRepository` and use it in `main.py`.

**Add a screen.** Add a state and an event to `kioskMachine.ts`, then a folder in `features`.

## Known limits

- Sessions are in memory, so run one backend process per kiosk.
- One garment at a time. Shirt and trousers together is Milestone 4.
- Demo mode places clothes by the on-screen outline. It does not detect the body.
