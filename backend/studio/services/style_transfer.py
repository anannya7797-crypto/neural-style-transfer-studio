from PIL import Image, ImageFilter

try:
    import numpy as np
    import torch
    import torch.nn.functional as F
except ImportError:  # pragma: no cover - fallback keeps import friendly before deps are installed.
    np = None
    torch = None
    F = None


class StyleTransferEngine:
    def __init__(self):
        self.device = "cpu"
        self.runtime_name = "pytorch-cpu" if torch is not None else "pillow-fallback"

    def apply(self, image, style_id, strength=0.75, max_size=768):
        resized = self._resize(image, max_size)
        if torch is None:
            return self._fallback(resized, style_id, strength)

        with torch.no_grad():
            tensor = self._pil_to_tensor(resized)
            stylized = self._style_tensor(tensor, style_id)
            blended = tensor.lerp(stylized, strength).clamp(0, 1)
            return self._tensor_to_pil(blended)

    def _style_tensor(self, tensor, style_id):
        if style_id == "mosaic":
            return self._mosaic(tensor)
        if style_id == "ink":
            return self._ink(tensor)
        if style_id == "neon":
            return self._neon(tensor)
        if style_id == "canvas":
            return self._canvas(tensor)
        return tensor

    def _mosaic(self, tensor):
        pooled = F.avg_pool2d(tensor, kernel_size=10, stride=10)
        blocky = F.interpolate(pooled, size=tensor.shape[-2:], mode="nearest")
        contrast = (blocky - 0.5) * 1.35 + 0.5
        return contrast.clamp(0, 1)

    def _ink(self, tensor):
        gray = tensor.mean(dim=1, keepdim=True)
        edges = self._edge_map(gray)
        washed = gray.repeat(1, 3, 1, 1) * 1.08
        return (washed - edges.repeat(1, 3, 1, 1) * 0.65).clamp(0, 1)

    def _neon(self, tensor):
        edges = self._edge_map(tensor.mean(dim=1, keepdim=True))
        shifted = torch.stack(
            [
                tensor[:, 0] * 1.25 + edges[:, 0] * 0.55,
                tensor[:, 1] * 0.9 + edges[:, 0] * 0.2,
                tensor[:, 2] * 1.35 + edges[:, 0] * 0.75,
            ],
            dim=1,
        )
        return shifted.clamp(0, 1)

    def _canvas(self, tensor):
        smooth = F.avg_pool2d(tensor, kernel_size=5, stride=1, padding=2)
        warm = torch.stack(
            [
                smooth[:, 0] * 1.1,
                smooth[:, 1] * 0.98,
                smooth[:, 2] * 0.86,
            ],
            dim=1,
        )
        texture = self._edge_map(tensor.mean(dim=1, keepdim=True)) * 0.18
        return (warm + texture.repeat(1, 3, 1, 1)).clamp(0, 1)

    def _edge_map(self, gray):
        kernel_x = torch.tensor(
            [[[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]]],
            dtype=gray.dtype,
            device=gray.device,
        ).unsqueeze(0)
        kernel_y = torch.tensor(
            [[[-1, -2, -1], [0, 0, 0], [1, 2, 1]]],
            dtype=gray.dtype,
            device=gray.device,
        ).unsqueeze(0)
        gx = F.conv2d(gray, kernel_x, padding=1)
        gy = F.conv2d(gray, kernel_y, padding=1)
        return torch.sqrt(gx.square() + gy.square()).clamp(0, 1)

    def _pil_to_tensor(self, image):
        data = torch.from_numpy(np.array(image, dtype=np.uint8))
        data = data.permute(2, 0, 1).float() / 255.0
        return data.unsqueeze(0).to(self.device)

    def _tensor_to_pil(self, tensor):
        array = (
            tensor.squeeze(0)
            .detach()
            .cpu()
            .mul(255)
            .byte()
            .permute(1, 2, 0)
            .numpy()
        )
        return Image.fromarray(array, mode="RGB")

    def _resize(self, image, max_size):
        longest = max(image.size)
        if longest <= max_size:
            return image.copy()
        scale = max_size / longest
        size = (round(image.width * scale), round(image.height * scale))
        return image.resize(size, Image.Resampling.LANCZOS)

    def _fallback(self, image, style_id, strength):
        if style_id == "ink":
            stylized = image.convert("L").convert("RGB").filter(ImageFilter.FIND_EDGES)
        elif style_id == "canvas":
            stylized = image.filter(ImageFilter.SMOOTH_MORE).filter(ImageFilter.EMBOSS)
        elif style_id == "neon":
            stylized = image.filter(ImageFilter.FIND_EDGES)
        else:
            stylized = image.resize((max(1, image.width // 10), max(1, image.height // 10))).resize(
                image.size,
                Image.Resampling.NEAREST,
            )
        return Image.blend(image, stylized, strength)
