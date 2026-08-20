import re


def extract_tax_data(text):

    taxpayer_match = re.search(
        r"Taxpayer Name:\s*(.+)",
        text,
        re.IGNORECASE
    )

    tax_type_match = re.search(
        r"Tax Type:\s*(.+)",
        text,
        re.IGNORECASE
    )

    tax_amount_match = re.search(
        r"Tax Amount:\s*([\d,]+(?:\.\d+)?)",
        text,
        re.IGNORECASE
    )

    claimed_amount_match = re.search(
        r"Claimed Amount:\s*([\d,]+(?:\.\d+)?)",
        text,
        re.IGNORECASE
    )

    recovered_amount_match = re.search(
        r"Recovered Amount:\s*([\d,]+(?:\.\d+)?)",
        text,
        re.IGNORECASE
    )


    taxpayer_name = (
        taxpayer_match.group(1).strip()
        if taxpayer_match
        else None
    )

    tax_type = (
        tax_type_match.group(1).strip()
        if tax_type_match
        else None
    )


    tax_amount = (
        float(tax_amount_match.group(1).replace(",", ""))
        if tax_amount_match
        else 0
    )

    claimed_amount = (
        float(
            claimed_amount_match.group(1).replace(",", "")
        )
        if claimed_amount_match
        else 0
    )

    recovered_amount = (
        float(
            recovered_amount_match.group(1).replace(",", "")
        )
        if recovered_amount_match
        else 0
    )


    return {
        "taxpayer_name": taxpayer_name,
        "tax_type": tax_type,
        "tax_amount": tax_amount,
        "claimed_amount": claimed_amount,
        "recovered_amount": recovered_amount
    }