import pandas as pd
import numpy as np


np.random.seed(42)

number_of_records = 500


taxpayer_id = np.arange(1001, 1001 + number_of_records)

tax_types = np.random.choice(
    ["GST", "Customs", "Excise"],
    number_of_records
)

business_types = np.random.choice(
    ["Retail", "Manufacturing", "Services", "Import", "Export"],
    number_of_records
)


tax_amount = np.random.randint(
    20000,
    500000,
    number_of_records
)


claimed_amount = (
    tax_amount * np.random.uniform(
        0.6,
        1.0,
        number_of_records
    )
).round(2)


recovered_percentage = np.random.uniform(
    0,
    1,
    number_of_records
)


recovered_amount = (
    claimed_amount * recovered_percentage
).round(2)


outstanding_amount = (
    claimed_amount - recovered_amount
).round(2)


previous_claims = np.random.randint(
    0,
    10,
    number_of_records
)


previous_recoveries = np.minimum(
    previous_claims,
    np.random.randint(0, 10, number_of_records)
)


claim_age_days = np.random.randint(
    10,
    365,
    number_of_records
)


documents_complete = np.random.choice(
    [0, 1],
    number_of_records,
    p=[0.2, 0.8]
)


dispute_flag = np.random.choice(
    [0, 1],
    number_of_records,
    p=[0.75, 0.25]
)


risk_score = (
    (outstanding_amount / claimed_amount) * 50
    + (dispute_flag * 25)
    + ((1 - documents_complete) * 15)
    + (claim_age_days / 365 * 10)
).clip(0, 100).round(2)


priority = []

for score in risk_score:

    if score >= 65:
        priority.append("High")

    elif score >= 35:
        priority.append("Medium")

    else:
        priority.append("Low")


recovery_status = []

for recovered, claimed in zip(
    recovered_amount,
    claimed_amount
):

    if recovered <= 0:
        recovery_status.append("Pending")

    elif recovered >= claimed:
        recovery_status.append("Full")

    else:
        recovery_status.append("Partial")


data = pd.DataFrame({

    "taxpayer_id": taxpayer_id,

    "tax_type": tax_types,

    "business_type": business_types,

    "tax_amount": tax_amount,

    "claimed_amount": claimed_amount,

    "recovered_amount": recovered_amount,

    "outstanding_amount": outstanding_amount,

    "previous_claims": previous_claims,

    "previous_recoveries": previous_recoveries,

    "claim_age_days": claim_age_days,

    "documents_complete": documents_complete,

    "dispute_flag": dispute_flag,

    "risk_score": risk_score,

    "recovery_status": recovery_status,

    "priority": priority
})


data.to_csv(
    "data/tax_recovery_dataset.csv",
    index=False
)


print("Dataset created successfully!")

print(
    f"Number of records: {len(data)}"
)

print(
    "\nPriority distribution:"
)

print(
    data["priority"].value_counts()
)