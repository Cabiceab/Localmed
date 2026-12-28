import io
from pathlib import Path

import numpy as np
from PIL import Image
from pydicom.dataset import Dataset, FileDataset
from pydicom.uid import ExplicitVRLittleEndian, generate_uid


def _png_bytes(size: int = 320, rgb: bool = False) -> bytes:
    buf = io.BytesIO()
    if rgb:
        array = np.zeros((size, size, 3), dtype=np.uint8)
        array[..., 0] = 40
        array[..., 1] = 120
        array[..., 2] = 200
        Image.fromarray(array, mode="RGB").save(buf, format="PNG")
    else:
        Image.fromarray(np.linspace(20, 220, size * size, dtype=np.uint8).reshape(size, size), mode="L").save(buf, format="PNG")
    return buf.getvalue()


def _jpeg_bytes() -> bytes:
    buf = io.BytesIO()
    Image.fromarray(np.linspace(15, 230, 320 * 320, dtype=np.uint8).reshape(320, 320), mode="L").save(buf, format="JPEG", quality=90)
    return buf.getvalue()


def _dicom_bytes(
    tmp_path: Path,
    *,
    bits: int = 8,
    window: bool = True,
    photometric: str = "MONOCHROME2",
    rgb: bool = False,
    name: str = "rx.dcm",
) -> bytes:
    file_meta = Dataset()
    file_meta.MediaStorageSOPClassUID = generate_uid()
    file_meta.MediaStorageSOPInstanceUID = generate_uid()
    file_meta.TransferSyntaxUID = ExplicitVRLittleEndian
    path = tmp_path / name
    ds = FileDataset(str(path), {}, file_meta=file_meta, preamble=b"\0" * 128)
    ds.PatientName = "PACIENTE^PRUEBA"
    ds.PatientID = "123456"
    ds.Modality = "CR"
    ds.Rows = 320
    ds.Columns = 320
    ds.PhotometricInterpretation = photometric
    ds.SamplesPerPixel = 3 if rgb else 1
    ds.BitsAllocated = bits
    ds.BitsStored = bits
    ds.HighBit = bits - 1
    ds.PixelRepresentation = 0
    if rgb:
        ds.PlanarConfiguration = 0
        pix = np.zeros((320, 320, 3), dtype=np.uint8)
        pix[..., 0] = 90
        pix[..., 1] = 140
        pix[..., 2] = 180
        ds.PixelData = pix.tobytes()
    else:
        dtype = np.uint8 if bits == 8 else np.uint16
        pix = np.linspace(0, (2**bits) - 1, 320 * 320, dtype=dtype).reshape(320, 320)
        ds.PixelData = pix.tobytes()
        if bits == 16:
            ds.RescaleSlope = 1
            ds.RescaleIntercept = -1024
    if window:
        ds.WindowCenter = 128 if bits == 8 else 40
        ds.WindowWidth = 256 if bits == 8 else 400
    ds.save_as(str(path), write_like_original=False)
    return path.read_bytes()


def _ingest(client, filename: str, content: bytes, content_type: str):
    return client.post("/api/v1/radiology/ingest", files=[("files", (filename, content, content_type))])


def _assert_preview_pixels(client, ingest_json: dict, rows: int = 320, cols: int = 320):
    assert ingest_json["images"], ingest_json
    image = ingest_json["images"][0]
    assert image.get("image_id"), image
    assert not image.get("error")
    image_id = image["image_id"]
    raw = client.get(f"/api/v1/radiology/images/{image_id}/pixels?frame=0")
    assert raw.status_code == 200
    assert raw.headers["content-type"].startswith("application/octet-stream")
    assert int(raw.headers["X-Rows"]) == rows
    assert int(raw.headers["X-Cols"]) == cols
    pixels = np.frombuffer(raw.content, dtype="<f4")
    assert pixels.size == rows * cols
    assert np.isfinite(pixels).any()
    preview = client.get(image["preview_url"])
    assert preview.status_code == 200
    meta = client.get(f"/api/v1/radiology/pixels/{ingest_json['study_id']}/{image_id}")
    assert meta.status_code == 200
    body = meta.json()
    assert body["rows"] == rows
    assert body["columns"] == cols
    assert body["pixels_b64"]
    return image_id


def test_png_upload_and_preview(client):
    ingest = _ingest(client, "torax.png", _png_bytes(), "image/png")
    assert ingest.status_code == 200
    _assert_preview_pixels(client, ingest.json())


def test_jpeg_upload_and_preview(client):
    ingest = _ingest(client, "torax.jpg", _jpeg_bytes(), "image/jpeg")
    assert ingest.status_code == 200
    _assert_preview_pixels(client, ingest.json())


def test_rgb_png_upload_and_preview(client):
    ingest = _ingest(client, "foto.png", _png_bytes(rgb=True), "image/png")
    assert ingest.status_code == 200
    _assert_preview_pixels(client, ingest.json())


def test_standard_dicom_preview(client, tmp_path):
    ingest = _ingest(client, "rx.dcm", _dicom_bytes(tmp_path, bits=8, window=True), "application/dicom")
    assert ingest.status_code == 200
    image_id = _assert_preview_pixels(client, ingest.json())
    raw = client.get(f"/api/v1/radiology/images/{image_id}/pixels?frame=0")
    assert raw.headers["X-Source-Type"] == "dicom"
    assert float(raw.headers["X-Window-Center"]) == 128
    assert float(raw.headers["X-Window-Width"]) == 256


def test_16bit_dicom_without_window_preview(client, tmp_path):
    ingest = _ingest(client, "rx16.dcm", _dicom_bytes(tmp_path, bits=16, window=False, name="rx16.dcm"), "application/dicom")
    assert ingest.status_code == 200
    image_id = _assert_preview_pixels(client, ingest.json())
    raw = client.get(f"/api/v1/radiology/images/{image_id}/pixels?frame=0")
    pixels = np.frombuffer(raw.content, dtype="<f4")
    assert pixels.min() < pixels.max()
    # Sin ventana DICOM el visor calcula percentiles; el endpoint no debe fallar.
    assert raw.headers["X-Window-Center"] in {"", "None"}
    assert raw.headers["X-Window-Width"] in {"", "None"}


def test_rgb_dicom_preview(client, tmp_path):
    ingest = _ingest(
        client,
        "rxrgb.dcm",
        _dicom_bytes(tmp_path, bits=8, window=False, photometric="RGB", rgb=True, name="rxrgb.dcm"),
        "application/dicom",
    )
    assert ingest.status_code == 200
    _assert_preview_pixels(client, ingest.json())


def test_malformed_png_does_not_500(client):
    ingest = _ingest(client, "roto.png", b"esto no es un png", "image/png")
    assert ingest.status_code == 200
    image = ingest.json()["images"][0]
    assert image.get("error")
    assert image.get("status") == 422
    assert "image_id" not in image or not image.get("image_id")


def test_malformed_dicom_does_not_500(client):
    ingest = _ingest(client, "roto.dcm", b"DICM-not-really", "application/dicom")
    assert ingest.status_code == 200
    image = ingest.json()["images"][0]
    assert image.get("error")
    assert image.get("status") == 422


def test_pixels_cors_exposes_dimension_headers(client):
    ingest = _ingest(client, "torax.png", _png_bytes(), "image/png")
    image_id = ingest.json()["images"][0]["image_id"]
    raw = client.get(
        f"/api/v1/radiology/images/{image_id}/pixels?frame=0",
        headers={"Origin": "https://tauri.localhost"},
    )
    assert raw.status_code == 200
    expose = raw.headers.get("access-control-expose-headers", "")
    exposed = {item.strip().lower() for item in expose.split(",") if item.strip()}
    for header in ("x-rows", "x-cols", "x-window-center", "x-window-width", "x-photometric", "x-source-type"):
        assert header in exposed
    assert raw.headers["X-Rows"] == "320"
    assert raw.headers["X-Cols"] == "320"


def test_preview_missing_image_returns_404(client):
    missing = client.get("/api/v1/radiology/images/no-existe/pixels?frame=0")
    assert missing.status_code == 404
