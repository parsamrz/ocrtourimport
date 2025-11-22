from PIL import Image, ImageEnhance

def preprocess_image(path: str) -> str:
    """
    Slight cleanup improves vision model accuracy.
    Saves processed file and returns its path.
    """
    img = Image.open(path)

    enhancer = ImageEnhance.Sharpness(img)
    img = enhancer.enhance(2.0)

    out = path.replace(".jpg", "_clean.jpg")
    img.save(out, quality=95)

    return out
