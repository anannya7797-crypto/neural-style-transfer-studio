# Neural Style Transfer Studio

Real-time artistic style transfer using a PyTorch inference service with a Django API and a React studio UI. The first build focuses on CPU-friendly, sub-second transformations, a clean upload-and-preview workflow, and an architecture that can later accept trained fast-style-transfer checkpoints.

## Features

- Upload an image and preview it in the browser.
- Choose from CPU-friendly artistic styles.
- Tune style strength, max image size, and output format.
- Run transfer through a Django REST-style endpoint.
- Keep the model layer isolated so trained PyTorch checkpoints can be plugged in later.

## Project Structure

```text
backend/
  manage.py
  neural_style_studio/
  studio/
frontend/
  src/
docs/
  system-design.md
```

## Quick Start

### Backend

Use Python 3.11 or 3.12 for PyTorch compatibility. Python 3.14 is very new, and PyTorch wheels may not be available for it yet.

```powershell
cd backend
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL printed by the frontend, usually `http://localhost:5173`.

## API

- `GET /api/health/` checks backend status.
- `GET /api/styles/` lists available styles.
- `POST /api/transfer/` accepts multipart form data:
  - `image`: image file
  - `style_id`: style identifier
  - `strength`: `0.0` to `1.0`
  - `max_size`: longest edge resize limit
  - `format`: `png`, `jpeg`, or `webp`

## Build Roadmap

1. MVP studio and CPU inference API.
2. Add trained fast neural style transfer checkpoints.
3. Add webcam/frame streaming mode.
4. Add gallery/history and downloadable comparison exports.
5. Add queueing and GPU acceleration for larger images.

