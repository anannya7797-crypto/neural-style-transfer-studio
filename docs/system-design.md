# Neural Style Transfer Studio: System Design

## Goal

Build a real-time artistic style transfer studio where users upload an image, select a style, tune intensity, and receive a stylized output with CPU-first inference. The application should feel interactive for common image sizes and remain easy to extend with trained PyTorch model checkpoints.

## Users

- Students demonstrating AI image processing pipelines.
- Creators who want quick artistic previews.
- Developers experimenting with PyTorch inference behind a web UI.

## Core Usage Flow

1. User opens the React studio.
2. User uploads an image.
3. The UI previews the original image locally.
4. User selects a style and adjusts strength or max size.
5. React sends a multipart request to Django.
6. Django validates input, runs CPU inference, and returns an image blob.
7. React displays the output and allows download.

## Functional Features

- Image upload with local preview.
- Style selection with style metadata.
- Adjustable strength slider.
- CPU-safe max-size control.
- Output format selection.
- Backend health check.
- API error display in the studio UI.

## Non-Functional Requirements

- CPU-first inference target: sub-second for resized images around 768 px longest edge.
- Stateless transfer endpoint for easy scaling.
- Model/service boundary that can switch from tensor-style presets to trained checkpoints.
- Simple local development with Django and Vite.
- CORS configured for the local React dev server.

## High-Level Architecture

```mermaid
flowchart LR
  Browser["React Studio"] -->|multipart image request| API["Django API"]
  API --> Validator["Upload Validation"]
  Validator --> Inference["PyTorch Style Service"]
  Inference --> Encoder["Image Encoder"]
  Encoder -->|image blob| Browser
```

## Backend Components

- `studio.views`: HTTP endpoints and request validation.
- `studio.services.style_transfer`: CPU style engine.
- `studio.styles`: available style registry.
- `neural_style_studio.settings`: Django project settings and CORS.

## Inference Strategy

The MVP uses PyTorch tensor operations to create fast artistic transformations without shipping large model weights. This gives the system a real PyTorch pipeline immediately while keeping local setup light.

The service boundary is intentionally shaped so trained feed-forward style networks can be added later:

```text
Image bytes -> PIL -> Tensor -> StyleEngine.apply(...) -> Tensor -> PIL -> Encoded bytes
```

Future checkpoint support can add:

- Per-style `.pth` files.
- A lightweight transformer network.
- Warm model cache at Django startup.
- Optional GPU device selection.

## API Design

### `GET /api/health/`

Returns:

```json
{
  "status": "ok",
  "service": "neural-style-transfer-studio"
}
```

### `GET /api/styles/`

Returns a list of style presets:

```json
{
  "styles": [
    {
      "id": "mosaic",
      "name": "Mosaic",
      "description": "Blocky color fields with sharpened contrast."
    }
  ]
}
```

### `POST /api/transfer/`

Request:

- `image`: file
- `style_id`: string
- `strength`: float between `0` and `1`
- `max_size`: integer between `256` and `1600`
- `format`: `png`, `jpeg`, or `webp`

Response:

- Binary image response.
- Headers include selected style and inference timing.

## Frontend Screens

The first screen is the actual studio:

- Left panel: upload, style, controls.
- Main area: original and stylized previews.
- Action row: run transfer and download result.

## Data Storage

The MVP is stateless and stores no uploaded images. Browser object URLs are used for local preview. Backend images live only in request memory.

## Security

- Limit accepted upload size.
- Validate image type using Pillow.
- Resize large images before inference.
- Disable CSRF only for the dedicated API endpoint in local-first MVP shape; production should use token-based auth or same-origin session protection.

## Performance Plan

- Resize longest image edge before tensor inference.
- Use `torch.no_grad()`.
- Keep transformations vectorized.
- Return `webp` by default for smaller responses.
- Add timing headers for profiling.

## Build Phases

1. Scaffold Django + React and tensor-style MVP.
2. Improve style quality with trained checkpoints.
3. Add batch/gallery history.
4. Add webcam streaming mode using frame throttling.
5. Package with Docker and production deployment settings.

