"""Synthetic three-page verification material for the local study demo."""
from io import BytesIO
from pathlib import Path
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject


def sample_pdf():
    writer = PdfWriter()
    for title, body in [
        ("DataFrame", "A DataFrame is a table with rows and named columns."),
        ("Column selection", "Column selection keeps only the fields needed for analysis."),
        ("GroupBy", "GroupBy splits records by a key. Our exercise uses CampusCode as its key.")
    ]:
        page = writer.add_blank_page(width=600,height=360)
        font = DictionaryObject({NameObject("/Type"): NameObject("/Font"),
                                 NameObject("/Subtype"): NameObject("/Type1"),
                                 NameObject("/BaseFont"): NameObject("/Helvetica")})
        page["/Resources"][NameObject("/Font")] = DictionaryObject({NameObject("/F1"):font})
        stream = DecodedStreamObject()
        stream.set_data(f"BT /F1 11 Tf 36 306 Td (ATHENA    /    PRACTICE NOTES    /    {len(writer.pages)}) Tj "
                        f"0 -70 Td /F1 24 Tf ({title}) Tj 0 -36 Td /F1 13 Tf ({body}) Tj ET".encode())
        page[NameObject("/Contents")] = writer._add_object(stream)
    pdf = BytesIO()
    writer.write(pdf)
    return pdf.getvalue()


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1]/"ATHENA-study-check.pdf"
    with path.open("xb") as f:
        f.write(sample_pdf())
    print(path)
