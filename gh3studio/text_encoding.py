"""Strict decoding for legacy chart and INI text, never modifying sources."""
import codecs
from pathlib import Path
from .model import ChartError


def read_song_text(path):
    """Return (text, encoding); reject malformed BOMs and binary controls.

    BOMs take precedence. Unmarked files use strict UTF-8, then Windows-1252.
    Unmarked UTF-16 is not guessed: embedded NULs fail validation.
    """
    path = Path(path)
    data = path.read_bytes()
    if data.startswith((codecs.BOM_UTF32_LE, codecs.BOM_UTF32_BE)):
        raise ChartError(f'{path}: UTF-32 is not a supported song text encoding')
    encoding = 'utf-8'
    try:
        if data.startswith(codecs.BOM_UTF8):
            encoding = 'utf-8-sig'
            text = data.decode(encoding)
        elif data.startswith(codecs.BOM_UTF16_LE):
            encoding = 'utf-16-le'
            text = data[2:].decode(encoding)
        elif data.startswith(codecs.BOM_UTF16_BE):
            encoding = 'utf-16-be'
            text = data[2:].decode(encoding)
        else:
            try:
                text = data.decode('utf-8')
            except UnicodeDecodeError:
                encoding = 'cp1252'
                text = data.decode(encoding)
    except UnicodeDecodeError as exc:
        raise ChartError(f'{path}: cannot decode {encoding} text: {exc}') from exc
    if any(ord(ch) < 32 and ch not in '\t\r\n' for ch in text):
        raise ChartError(f'{path}: unexpected binary/control characters in {encoding} text')
    return text, encoding
