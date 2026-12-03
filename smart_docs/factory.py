"""Factory: choose the Document class by file extension. New formats are registered, not hard-coded."""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from smart_docs.document import Document, ImageDocument, TextDocument
from smart_docs.ocr import OcrEngine, TesseractAdapter

Creator = Callable[[Path], Document]


class DocumentFactory:
    """.txt/.md -> TextDocument; .png/.jpg/.jpeg/.tif/.tiff -> ImageDocument with the factory's OCR
    (TesseractAdapter if none is given); anything else -> ValueError.

    Uses a registry (extension -> creator), so a new format is added with register(), not by editing code
    (Open/Closed principle).
    """

    TEXT_EXTENSIONS = (".txt", ".md")
    IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".tif", ".tiff")

    def __init__(self, ocr: OcrEngine | None = None):
        self.ocr = ocr if ocr is not None else TesseractAdapter()
        self._registry: dict[str, Creator] = {}
        for ext in self.TEXT_EXTENSIONS:
            self.register(ext, TextDocument)
        for ext in self.IMAGE_EXTENSIONS:
            self.register(ext, self._create_image)

    def _create_image(self, path: Path) -> Document:
        return ImageDocument(path, self.ocr)

    @staticmethod
    def _normalize(extension: str) -> str:
        ext = extension.strip().lower()
        if not ext:
            raise ValueError("extension cannot be empty")
        return ext if ext.startswith(".") else "." + ext

    def register(self, extension: str, creator: Creator) -> None:
        if not callable(creator):
            raise TypeError("creator must be callable")
        self._registry[self._normalize(extension)] = creator

    def create(self, path: str | Path) -> Document:
        path = Path(path)
        creator = self._registry.get(path.suffix.lower())
        if creator is None:
            raise ValueError(f"Unsupported file type: {path.suffix or '(none)'}")
        return creator(path)
