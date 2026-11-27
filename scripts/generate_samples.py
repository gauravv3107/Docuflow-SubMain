"""Generate reproducible synthetic test fixtures under samples/generated/."""
import io
import json
from pathlib import Path
from pypdf import PdfWriter
from pypdf.generic import ArrayObject, DictionaryObject, NameObject, TextStringObject, DecodedStreamObject

OUT = Path(__file__).resolve().parents[1] / "samples" / "generated"
OUT.mkdir(parents=True, exist_ok=True)


def make_pdf(pages=1, encrypted=False, js_marker=False, embedded_marker=False):
    writer = PdfWriter()
    for _ in range(pages):
        writer.add_blank_page(72, 72)
    if js_marker:
        action = DictionaryObject({
            NameObject("/Type"): NameObject("/Action"),
            NameObject("/S"): NameObject("/JavaScript"),
            NameObject("/JS"): TextStringObject("/* synthetic inert marker */"),
        })
        writer._root_object.update({NameObject("/OpenAction"): action})
    if embedded_marker:
        ef_stream = DecodedStreamObject()
        ef_stream.set_data(b"synthetic embedded payload")
        ef_stream.update({NameObject("/Type"): NameObject("/EmbeddedFile")})
        ef_ref = writer._add_object(ef_stream)
        filespec = DictionaryObject({
            NameObject("/Type"): NameObject("/Filespec"),
            NameObject("/F"): TextStringObject("synthetic.txt"),
            NameObject("/EF"): DictionaryObject({NameObject("/F"): ef_ref}),
        })
        names_dict = DictionaryObject({
            NameObject("/EmbeddedFiles"): DictionaryObject({
                NameObject("/Names"): ArrayObject([TextStringObject("synthetic.txt"), writer._add_object(filespec)])
            })
        })
        writer._root_object.update({NameObject("/Names"): names_dict})
    if encrypted:
        writer.encrypt("synthetic")
    buf = io.BytesIO()
    writer.write(buf)
    return buf.getvalue()


def main():
    small = make_pdf(pages=1)
    (OUT / "valid-small.pdf").write_bytes(small)
    (OUT / "content-duplicate.pdf").write_bytes(small)
    (OUT / "valid-multipage.pdf").write_bytes(make_pdf(pages=3))
    (OUT / "dup-name-first.pdf").write_bytes(make_pdf(pages=1))
    (OUT / "dup-name-second.pdf").write_bytes(make_pdf(pages=2))
    (OUT / "empty.pdf").write_bytes(b"")
    (OUT / "notes.txt").write_bytes(b"Synthetic plain text document.\n")
    (OUT / "harmless.exe").write_bytes(b"MZ-synthetic-not-executable")
    (OUT / "renamed-non-pdf.pdf").write_bytes(b"Plain text masquerading as PDF")
    (OUT / "corrupt.pdf").write_bytes(b"%PDF-1.4\n1 0 obj\n<< /broken")
    (OUT / "encrypted.pdf").write_bytes(make_pdf(pages=1, encrypted=True))
    (OUT / "zero-pages.pdf").write_bytes(make_pdf(pages=0))
    (OUT / "js-marker.pdf").write_bytes(make_pdf(pages=1, js_marker=True))
    (OUT / "embedded-marker.pdf").write_bytes(make_pdf(pages=1, embedded_marker=True))
    (OUT / "oversized.pdf").write_bytes(b"%PDF-1.4\n" + b"0" * (10 * 1024 * 1024 - 8))
    (OUT / "traversal-manifest.json").write_text(
        json.dumps({"upload_filename": "..\\..\\evil.pdf", "note": "Synthetic traversal label test"}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Generated {len(list(OUT.iterdir()))} synthetic sample files in {OUT}")


if __name__ == "__main__":
    main()
