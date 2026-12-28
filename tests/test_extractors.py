from camit.extractors import extract_text


def test_extracts_utf8_text(tmp_path):
    path = tmp_path / "notes.txt"
    path.write_text("CAMIT local search", encoding="utf-8")
    assert extract_text(path) == "CAMIT local search"


def test_extracts_markdown(tmp_path):
    path = tmp_path / "readme.md"
    path.write_text("# Heading\nA useful paragraph.", encoding="utf-8")
    assert "A useful paragraph" in extract_text(path)


def test_extracts_html_without_script_or_style(tmp_path):
    path = tmp_path / "page.html"
    path.write_text(
        "<html><style>hidden css</style><body>Hello <b>world</b>"
        "<script>secret()</script></body></html>",
        encoding="utf-8",
    )
    result = extract_text(path)
    assert "Hello" in result and "world" in result
    assert "hidden css" not in result and "secret" not in result


def test_extracts_utf16_text(tmp_path):
    path = tmp_path / "unicode.txt"
    path.write_text("Zażółć gęślą jaźń", encoding="utf-16")
    assert "Zażółć" in extract_text(path)


def test_rejects_unknown_binary_format(tmp_path):
    import pytest

    path = tmp_path / "archive.unknown"
    path.write_bytes(b"\x00\x01\x02")
    with pytest.raises(ValueError, match="Unsupported text format"):
        extract_text(path)


def test_extracts_xlsx_workbook_when_optional_dependency_is_installed(tmp_path):
    openpyxl = __import__("pytest").importorskip("openpyxl")
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = "Project"
    sheet.append(["Feature", "Status"])
    sheet.append(["Semantic search", "Planned"])
    path = tmp_path / "features.xlsx"
    workbook.save(path)
    workbook.close()

    result = extract_text(path)
    assert "Project" in result
    assert "Semantic search" in result
    assert "Planned" in result


def test_extracts_image_metadata_when_pillow_is_installed(tmp_path):
    pytest = __import__("pytest")
    Image = pytest.importorskip("PIL.Image")

    path = tmp_path / "sample.png"
    Image.new("RGB", (32, 24), color="white").save(path)

    result = extract_text(path)
    assert "sample.png" in result
    assert "Dimensions: 32 x 24" in result
    assert "Format: PNG" in result


def test_extracts_powerpoint_text_when_optional_dependency_is_installed(tmp_path):
    pptx = __import__("pytest").importorskip("pptx")
    presentation = pptx.Presentation()
    slide = presentation.slides.add_slide(presentation.slide_layouts[5])
    shape = slide.shapes.add_textbox(0, 0, 4000000, 500000)
    shape.text = "CAMIT product roadmap"
    path = tmp_path / "roadmap.pptx"
    presentation.save(path)

    result = extract_text(path)
    assert "Slide 1" in result
    assert "CAMIT product roadmap" in result


def test_extracts_eml_headers_body_and_attachment_names(tmp_path):
    message = (
        "From: sender@example.test\n"
        "To: recipient@example.test\n"
        "Subject: CAMIT project update\n"
        "MIME-Version: 1.0\n"
        "Content-Type: multipart/mixed; boundary=demo\n\n"
        "--demo\nContent-Type: text/plain; charset=utf-8\n\n"
        "The local search prototype is ready.\n"
        "--demo\nContent-Type: text/plain; name=notes.txt\n"
        "Content-Disposition: attachment; filename=notes.txt\n\n"
        "attachment searchable contents\n"
        "--demo--\n"
    )
    path = tmp_path / "message.eml"
    path.write_text(message, encoding="utf-8")

    result = extract_text(path)
    assert "CAMIT project update" in result
    assert "local search prototype" in result
    assert "notes.txt" in result
    assert "attachment searchable contents" in result
