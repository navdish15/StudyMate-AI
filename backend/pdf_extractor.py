
from pypdf import PdfReader
from pypdf.errors import PdfReadError


def extract_text_from_pdf(pdf_path):
    """
    Extract readable text from a PDF, page by page.
    Returns a list containing page numbers and extracted text.
    """

    try:
        reader = PdfReader(pdf_path, strict=False)

        # Reject encrypted PDFs
        if reader.is_encrypted:
            raise ValueError(
                "This PDF is password-protected. "
                "Please upload an unlocked PDF."
            )

        if len(reader.pages) == 0:
            raise ValueError("The PDF contains no pages.")

        extracted_pages = []

        for page_number, page in enumerate(
            reader.pages, start=1
        ):
            try:
                text = page.extract_text() or ""
                text = text.strip()

                if text:
                    extracted_pages.append({
                        "page_number": page_number,
                        "text": text
                    })

            except Exception:
                # Skip an individual page if extraction fails.
                continue

        if not extracted_pages:
            raise ValueError(
                "No readable text found. "
                "The PDF may be scanned or image-based."
            )

        return extracted_pages

    except ValueError:
        raise

    except (PdfReadError, OSError) as error:
        raise ValueError(
            "The PDF is corrupted or cannot be read."
        ) from error

    except Exception as error:
        raise ValueError(
            "PDF extraction failed. Please try another PDF."
        ) from error
