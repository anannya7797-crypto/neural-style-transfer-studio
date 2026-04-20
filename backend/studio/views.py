import io
import time

from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST
from PIL import Image, UnidentifiedImageError

from .services.style_transfer import StyleTransferEngine
from .styles import STYLES, get_style

MAX_UPLOAD_BYTES = 8 * 1024 * 1024
OUTPUT_FORMATS = {"png": "PNG", "jpeg": "JPEG", "webp": "WEBP"}
engine = StyleTransferEngine()


@require_GET
def health(_request):
    return JsonResponse(
        {
            "status": "ok",
            "service": "neural-style-transfer-studio",
            "backend": "django",
            "inference": engine.runtime_name,
        }
    )


@require_GET
def styles(_request):
    return JsonResponse({"styles": STYLES})


@csrf_exempt
@require_POST
def transfer(request):
    uploaded = request.FILES.get("image")
    if uploaded is None:
        return JsonResponse({"error": "Upload an image file using the 'image' field."}, status=400)

    if uploaded.size > MAX_UPLOAD_BYTES:
        return JsonResponse({"error": "Image is larger than the 8 MB upload limit."}, status=400)

    style_id = request.POST.get("style_id", "mosaic")
    style = get_style(style_id)
    if style is None:
        return JsonResponse({"error": f"Unknown style_id '{style_id}'."}, status=400)

    try:
        strength = float(request.POST.get("strength", "0.75"))
        max_size = int(request.POST.get("max_size", "768"))
    except ValueError:
        return JsonResponse({"error": "strength must be a float and max_size must be an integer."}, status=400)

    output_format_key = request.POST.get("format", "webp").lower()
    output_format = OUTPUT_FORMATS.get(output_format_key)
    if output_format is None:
        return JsonResponse({"error": "format must be one of png, jpeg, or webp."}, status=400)

    strength = min(max(strength, 0.0), 1.0)
    max_size = min(max(max_size, 256), 1600)

    try:
        image = Image.open(uploaded).convert("RGB")
    except UnidentifiedImageError:
        return JsonResponse({"error": "The uploaded file is not a readable image."}, status=400)

    start = time.perf_counter()
    result = engine.apply(image=image, style_id=style_id, strength=strength, max_size=max_size)
    elapsed_ms = round((time.perf_counter() - start) * 1000, 2)

    buffer = io.BytesIO()
    save_kwargs = {"quality": 90} if output_format in {"JPEG", "WEBP"} else {}
    result.save(buffer, format=output_format, **save_kwargs)
    buffer.seek(0)

    response = HttpResponse(buffer.getvalue(), content_type=f"image/{output_format_key}")
    response["X-Style-Id"] = style_id
    response["X-Inference-Ms"] = str(elapsed_ms)
    return response
