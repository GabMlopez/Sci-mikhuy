from io import BytesIO

from fastapi import APIRouter, File, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError

from app.core.config import settings

router = APIRouter(prefix="/api/analyze-image", tags=["analysis"])
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP", "GIF"}


@router.post("")
async def analyze_image(image: UploadFile = File(...)) -> dict:
    if image.content_type not in {"image/jpeg", "image/png", "image/webp", "image/gif"}:
        raise HTTPException(status_code=415, detail="Selecciona un archivo JPEG, PNG, WEBP o GIF.")
    data = await image.read(settings.max_image_size_mb * 1024 * 1024 + 1)
    if not data:
        raise HTTPException(status_code=422, detail="El archivo de imagen está vacío.")
    if len(data) > settings.max_image_size_mb * 1024 * 1024:
        raise HTTPException(status_code=413, detail="La imagen supera el tamaño máximo permitido.")
    try:
        with Image.open(BytesIO(data)) as loaded:
            if loaded.format not in ALLOWED_FORMATS:
                raise HTTPException(status_code=415, detail="El contenido no es una imagen admitida.")
            loaded.verify()
    except (UnidentifiedImageError, OSError) as exc:
        raise HTTPException(status_code=415, detail="El archivo seleccionado no es una imagen válida.") from exc
    finally:
        await image.close()
    return {
        "simulated": True,
        "suggested_dish": "Bowl de quinua y vegetales",
        "message": "Análisis en desarrollo. Este resultado es demostrativo y no proviene de un modelo de visión.",
    }
