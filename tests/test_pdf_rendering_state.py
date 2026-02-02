from __future__ import annotations

import importlib.util
from pathlib import Path
import sys


class _FakeCanvasInstance:
    def __init__(self) -> None:
        self.set_font_calls = 0
        self.pages = 0

    def setFont(self, *_args) -> None:
        self.set_font_calls += 1

    def setLineWidth(self, *_args) -> None:
        pass

    def setFillColorRGB(self, *_args) -> None:
        pass

    def rect(self, *_args, **_kwargs) -> None:
        pass

    def drawString(self, *_args) -> None:
        pass

    def showPage(self) -> None:
        self.pages += 1

    def save(self) -> None:
        pass


class _FakeCanvasModule:
    def __init__(self, instance: _FakeCanvasInstance) -> None:
        self._instance = instance

    def Canvas(self, *_args, **_kwargs) -> _FakeCanvasInstance:
        return self._instance


def test_render_pdf_sets_font_after_each_showpage(monkeypatch) -> None:
    project_root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(project_root))
    spec = importlib.util.spec_from_file_location(
        "create_pdfs", project_root / "create_pdfs.py"
    )
    assert spec and spec.loader
    create_pdfs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(create_pdfs)

    fake = _FakeCanvasInstance()
    monkeypatch.setattr(
        create_pdfs,
        "ensure_reportlab",
        lambda: (_FakeCanvasModule(fake), (595, 842), None, None),
    )
    rows = [("ZAŻÓŁĆ", "Ą", "Ę")] * 3

    create_pdfs.render_pdf(
        rows=rows,
        output_path=Path("unused.pdf"),
        rows_per_page=2,
        font_name="DejaVuSans",
        font_size=9,
    )

    assert fake.pages == 2
    assert fake.set_font_calls == 2
