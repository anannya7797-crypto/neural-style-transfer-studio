STYLES = [
    {
        "id": "mosaic",
        "name": "Mosaic",
        "description": "Blocky color fields with crisp contrast.",
        "accent": "#e9b44c",
    },
    {
        "id": "ink",
        "name": "Ink Wash",
        "description": "Soft monochrome tones with edge emphasis.",
        "accent": "#2f4858",
    },
    {
        "id": "neon",
        "name": "Neon Pop",
        "description": "Bright color separation and luminous edges.",
        "accent": "#00b4d8",
    },
    {
        "id": "canvas",
        "name": "Canvas Oil",
        "description": "Warm painterly texture with gentle smoothing.",
        "accent": "#a44a3f",
    },
]


def get_style(style_id):
    return next((style for style in STYLES if style["id"] == style_id), None)

