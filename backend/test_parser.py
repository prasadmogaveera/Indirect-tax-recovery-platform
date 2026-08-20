from app.pdf.parser import extract_tax_data


text = """
INDIRECT TAX CLAIM

Taxpayer Name: XYZ Enterprises

Tax Type: GST

Tax Amount: 80000

Claimed Amount: 70000

Recovered Amount: 25000

Claim Date: 20-08-2026
"""


result = extract_tax_data(text)


print("Extracted Tax Data:")
print(result)