from pathlib import Path

import numpy as np
from PIL import Image

from localmed.radiology import deidentify_dicom, load_image, quality_check, to_preview_png


def _write_png(path: Path, value: int | None = None) -> None:
    if value is None:
        array = np.linspace(20, 220, 320 * 320, dtype=np.uint8).reshape(320, 320)
    else:
        array = np.full((320, 320), value, dtype=np.uint8)
    Image.fromarray(array, mode="L").save(path)


def test_png_quality_and_preview(tmp_path):
    src = tmp_path / "rx.png"
    _write_png(src)
    array, meta, source = load_image(src)
    assert source == "raster"
    quality = quality_check(array, meta)
    assert quality["adequate"] is True
    preview = to_preview_png(array, tmp_path / "preview.png")
    assert preview.is_file()


def test_blank_image_flagged(tmp_path):
    src = tmp_path / "blank.png"
    _write_png(src, 0)
    array, meta, _ = load_image(src)
    quality = quality_check(array, meta)
    assert quality["adequate"] is False


def test_dicom_roundtrip_and_deid(tmp_path):
    import pydicom
    from pydicom.dataset import Dataset, FileDataset
    from pydicom.uid import ExplicitVRLittleEndian, generate_uid

    file_meta = Dataset()
    file_meta.MediaStorageSOPClassUID = generate_uid()
    file_meta.MediaStorageSOPInstanceUID = generate_uid()
    file_meta.TransferSyntaxUID = ExplicitVRLittleEndian
    ds = FileDataset(str(tmp_path / "rx.dcm"), {}, file_meta=file_meta, preamble=b"\0" * 128)
    ds.PatientName = "PACIENTE^PRUEBA"
    ds.PatientID = "123456"
    ds.PatientBirthDate = "19700101"
    ds.Modality = "CR"
    ds.ViewPosition = "PA"
    ds.Rows = 320
    ds.Columns = 320
    ds.PhotometricInterpretation = "MONOCHROME2"
    ds.SamplesPerPixel = 1
    ds.BitsAllocated = 8
    ds.BitsStored = 8
    ds.HighBit = 7
    ds.PixelRepresentation = 0
    pixels = np.linspace(0, 255, 320 * 320, dtype=np.uint8).reshape(320, 320)
    ds.PixelData = pixels.tobytes()
    src = tmp_path / "rx.dcm"
    ds.save_as(str(src), write_like_original=False)

    array, meta, source = load_image(src)
    assert source == "dicom"
    assert meta["modality"] == "CR"
    dest = tmp_path / "anon.dcm"
    info = deidentify_dicom(src, dest)
    assert "PatientName" in info["removed_tags"]
    anon = pydicom.dcmread(str(dest))
    assert str(anon.PatientName) == "ANON"
    assert str(anon.PatientID) == "ANON"
