from app.pdf.extractor import extract_text_from_pdf


pdf_path = "test_claim.pdf"


text = extract_text_from_pdf(pdf_path)


print("Extracted PDF Text:")
print("--------------------")
print(text)