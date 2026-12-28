import base64
from dataclasses import asdict
from io import BytesIO

from flask import Flask, Response, jsonify, render_template, request
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

from classifier import ModelUnavailable, classify

register_heif_opener()
app = Flask(__name__)
LIMIT = 10 * 1024**2
app.config.update(MAX_CONTENT_LENGTH=LIMIT + 65536, MAX_FORM_PARTS=4)


@app.get("/")
def home() -> str:
    return render_template("index.html")


@app.errorhandler(413)
def too_large(error: Exception | None = None) -> tuple[Response, int]:
    return jsonify(error="Choose a photo no larger than 10 MB."), 413


@app.post("/classify")
def predict() -> Response | tuple[Response, int]:
    upload = request.files.get("photo")
    if upload is None:
        return jsonify(error="Choose a photo first."), 400
    data = upload.read(LIMIT + 1)
    if len(data) > LIMIT:
        return too_large()
    try:
        with Image.open(
            BytesIO(data), formats=["JPEG", "PNG", "WEBP", "HEIF"]
        ) as source:
            if source.width * source.height > 25_000_000:
                return jsonify(
                    error="Choose a smaller photo (up to 25 megapixels)."
                ), 413
            source.thumbnail((1280, 1280))
            photo = ImageOps.exif_transpose(source).convert("RGB")
    except (
        OSError,
        ValueError,
        SyntaxError,
        OverflowError,
        Image.DecompressionBombError,
    ):
        return jsonify(
            error="Cannot open this photo. Try a JPEG, PNG, WebP or HEIC file."
        ), 422
    try:
        prediction = classify(photo)
    except ModelUnavailable:
        app.logger.exception("Unable to load the vehicle classifier")
        return jsonify(
            error="Model unavailable. Check models/vehicle.pt on the server."
        ), 503
    preview = BytesIO()
    photo.info.clear()
    photo.save(preview, "JPEG", quality=88)
    response = jsonify(
        **asdict(prediction), preview=base64.b64encode(preview.getvalue()).decode()
    )
    response.cache_control.no_store = True
    return response
