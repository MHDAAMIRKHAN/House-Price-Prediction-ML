import os
import pandas as pd
import numpy as np
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score


# ---------------------------------------------------------
# 1. Create project directories
# ---------------------------------------------------------

os.makedirs("data", exist_ok=True)
os.makedirs("model", exist_ok=True)


# ---------------------------------------------------------
# 2. Generate demo house-price dataset
# ---------------------------------------------------------

np.random.seed(42)

locations = [
    "Delhi",
    "Noida",
    "Gurgaon",
    "Faridabad",
    "Ghaziabad"
]

furnishing_options = [
    "Unfurnished",
    "Semi-Furnished",
    "Furnished"
]

rows = []

for _ in range(1500):

    location = np.random.choice(locations)

    area = np.random.randint(500, 4500)

    bedrooms = np.random.randint(1, 6)

    bathrooms = max(1, bedrooms + np.random.randint(-1, 2))

    property_age = np.random.randint(0, 31)

    floor = np.random.randint(0, 21)

    total_floors = max(
        floor + 1,
        np.random.randint(1, 25)
    )

    parking = np.random.randint(0, 3)

    furnishing = np.random.choice(
        furnishing_options
    )

    # Base price per sq ft
    location_price = {
        "Delhi": 11500,
        "Gurgaon": 13000,
        "Noida": 8500,
        "Faridabad": 5500,
        "Ghaziabad": 6000
    }[location]

    # Furnishing adjustment
    furnishing_bonus = {
        "Unfurnished": 0,
        "Semi-Furnished": 250000,
        "Furnished": 500000
    }[furnishing]

    # Calculate synthetic price
    price = (
        area * location_price
        + bedrooms * 350000
        + bathrooms * 150000
        + parking * 200000
        + furnishing_bonus
        - property_age * 50000
        + floor * 25000
    )

    # Add realistic variation
    noise = np.random.normal(
        0,
        max(price * 0.08, 100000)
    )

    price = max(
        1000000,
        price + noise
    )

    rows.append([
        location,
        area,
        bedrooms,
        bathrooms,
        property_age,
        floor,
        total_floors,
        parking,
        furnishing,
        round(price)
    ])


columns = [
    "location",
    "area_sqft",
    "bedrooms",
    "bathrooms",
    "property_age",
    "floor",
    "total_floors",
    "parking",
    "furnishing",
    "price"
]

df = pd.DataFrame(
    rows,
    columns=columns
)


# ---------------------------------------------------------
# 3. Save dataset
# ---------------------------------------------------------

dataset_path = "data/house_data.csv"

df.to_csv(
    dataset_path,
    index=False
)

print(f"Dataset created: {dataset_path}")
print(f"Total records: {len(df)}")


# ---------------------------------------------------------
# 4. Prepare features and target
# ---------------------------------------------------------

X = df.drop(
    "price",
    axis=1
)

y = df["price"]


categorical_features = [
    "location",
    "furnishing"
]

numerical_features = [
    "area_sqft",
    "bedrooms",
    "bathrooms",
    "property_age",
    "floor",
    "total_floors",
    "parking"
]


# ---------------------------------------------------------
# 5. Preprocessing
# ---------------------------------------------------------

preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(
                handle_unknown="ignore"
            ),
            categorical_features
        ),
        (
            "numerical",
            StandardScaler(),
            numerical_features
        )
    ]
)


# ---------------------------------------------------------
# 6. Machine Learning model
# ---------------------------------------------------------

model = RandomForestRegressor(
    n_estimators=300,
    max_depth=18,
    min_samples_split=4,
    random_state=42,
    n_jobs=-1
)


pipeline = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("model", model)
    ]
)


# ---------------------------------------------------------
# 7. Train-test split
# ---------------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42
)


# ---------------------------------------------------------
# 8. Train
# ---------------------------------------------------------

print("Training model...")

pipeline.fit(
    X_train,
    y_train
)


# ---------------------------------------------------------
# 9. Evaluate
# ---------------------------------------------------------

predictions = pipeline.predict(
    X_test
)

mae = mean_absolute_error(
    y_test,
    predictions
)

r2 = r2_score(
    y_test,
    predictions
)

print("\nModel Evaluation")
print("-----------------------")
print(f"MAE: ₹{mae:,.0f}")
print(f"R² Score: {r2:.4f}")


# ---------------------------------------------------------
# 10. Save model
# ---------------------------------------------------------

model_path = "model/house_price_model.pkl"

joblib.dump(
    pipeline,
    model_path
)

print("\nModel saved successfully.")
print(f"Location: {model_path}")