import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, classification_report


# Path to our dataset
DATASET_PATH = "data/tax_recovery_dataset.csv"


# Load dataset
df = pd.read_csv(DATASET_PATH)

print("Dataset shape:")
print(df.shape)

print("\nFirst 5 rows:")
print(df.head())


# Features used by the ML model
features = [
    "tax_amount",
    "claimed_amount",
    "recovered_amount",
    "outstanding_amount",
    "previous_claims",
    "previous_recoveries",
    "claim_age_days",
    "documents_complete",
    "dispute_flag",
    "risk_score"
]


# Input features
X = df[features]


# Target
y = df["priority"]


# Split dataset into training and testing data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)


# Create Decision Tree model
model = DecisionTreeClassifier(
    random_state=42,
    max_depth=5
)


# Train model
model.fit(X_train, y_train)


# Make predictions
predictions = model.predict(X_test)


# Calculate accuracy
accuracy = accuracy_score(
    y_test,
    predictions
)


print("\nModel Accuracy:")
print(accuracy)


# Detailed evaluation
print("\nClassification Report:")
print(
    classification_report(
        y_test,
        predictions
    )
)


# Prediction function
def predict_priority(
    tax_amount,
    claimed_amount,
    recovered_amount,
    outstanding_amount,
    previous_claims,
    previous_recoveries,
    claim_age_days,
    documents_complete,
    dispute_flag,
    risk_score
):

    input_data = pd.DataFrame([{
        "tax_amount": tax_amount,
        "claimed_amount": claimed_amount,
        "recovered_amount": recovered_amount,
        "outstanding_amount": outstanding_amount,
        "previous_claims": previous_claims,
        "previous_recoveries": previous_recoveries,
        "claim_age_days": claim_age_days,
        "documents_complete": documents_complete,
        "dispute_flag": dispute_flag,
        "risk_score": risk_score
    }])

    prediction = model.predict(input_data)

    return prediction[0]

