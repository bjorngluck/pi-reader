"""A PDF with a text layer becomes the same paragraph blocks as a text file."""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import render


class PdfTests(unittest.TestCase):
    def test_pdf_text_is_a_paragraph(self):
        from pypdf import PdfWriter

        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)
        # pypdf can attach text via a content stream that extract_text reads.
        # A blank page has no text and must be refused.
        with tempfile.TemporaryDirectory() as tmp:
            blank = os.path.join(tmp, "blank.pdf")
            with open(blank, "wb") as handle:
                writer.write(handle)
            with self.assertRaises(SystemExit):
                render.parse_pdf(blank)

    def test_pdf_sentence_is_kept(self):
        from pypdf import PdfReader, PdfWriter
        from pypdf.generic import DecodedStreamObject, NameObject, DictionaryObject

        # Build a one-page PDF whose text layer is a single sentence.
        writer = PdfWriter()
        page = writer.add_blank_page(width=300, height=200)
        stream = DecodedStreamObject()
        stream.set_data(b"BT /F1 12 Tf 72 100 Td (It is a truth universally acknowledged.) Tj ET")
        font = DictionaryObject({
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        })
        resources = DictionaryObject({
            NameObject("/Font"): DictionaryObject({NameObject("/F1"): font}),
        })
        page[NameObject("/Contents")] = stream
        page[NameObject("/Resources")] = resources
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "line.pdf")
            with open(path, "wb") as handle:
                writer.write(handle)
            # Confirm the library can see the sentence before we trust the parser.
            seen = PdfReader(path).pages[0].extract_text() or ""
            if "truth" not in seen:
                self.skipTest("this pypdf build did not extract the sample text")
            blocks, images = render.parse_pdf(path)
        self.assertEqual(images, {})
        self.assertTrue(any(kind == "p" and "truth" in text for kind, text in blocks))


if __name__ == "__main__":
    unittest.main()
