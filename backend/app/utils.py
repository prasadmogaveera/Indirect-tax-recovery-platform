def calculate_recovery(claimed_amount, recovered_amount):

    if claimed_amount <= 0:
        return {
            "outstanding_amount": 0,
            "recovery_percentage": 0,
            "recovery_status": "Pending"
        }

    outstanding_amount = claimed_amount - recovered_amount

    recovery_percentage = (
        recovered_amount / claimed_amount
    ) * 100

    if recovered_amount <= 0:
        recovery_status = "Pending"

    elif recovered_amount >= claimed_amount:
        recovery_status = "Full"

    else:
        recovery_status = "Partial"

    return {
        "outstanding_amount": round(
            outstanding_amount,
            2
        ),
        "recovery_percentage": round(
            recovery_percentage,
            2
        ),
        "recovery_status": recovery_status
    }