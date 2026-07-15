import pandas as pd
import pickle

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor,
    ExtraTreesRegressor,
    VotingRegressor
)
from sklearn.metrics import (
    r2_score,
    mean_absolute_error,
    mean_squared_error
)

# =====================================
# Load Dataset
# =====================================

df = pd.read_excel(
    r"C:\Users\DELL\Downloads\Household_Electricity_Consumption_Dataset.xlsx"
)

print("Dataset Loaded Successfully")
print(df.head())

# =====================================
# Encode Categorical Columns
# =====================================

encoders = {}

categorical_columns = df.select_dtypes(include="object").columns

for col in categorical_columns:

    le = LabelEncoder()

    df[col] = le.fit_transform(df[col].astype(str))

    encoders[col] = le

print("\nCategorical Columns Encoded Successfully")

# =====================================
# Remove Unnecessary Columns
# =====================================

drop_columns = [
    "Record_ID",
    "Household_ID",
    "Date",
    "Time"
]

for col in drop_columns:

    if col in df.columns:

        df.drop(col, axis=1, inplace=True)

print("\nUnused Columns Removed")

# =====================================
# Features and Target
# =====================================

X = df.drop("Target_Next_Day_Consumption_kWh", axis=1)

y = df["Target_Next_Day_Consumption_kWh"]

print("\nFeatures and Target Created")

# =====================================
# Train Test Split
# =====================================

X_train, X_test, y_train, y_test = train_test_split(

    X,

    y,

    test_size=0.20,

    random_state=42

)

print("\nTrain-Test Split Completed")

# =====================================
# Train Individual Models
# =====================================

print("\nTraining Random Forest...")

rf = RandomForestRegressor(

    n_estimators=200,

    random_state=42

)

rf.fit(X_train, y_train)

print("Random Forest Completed")

# -------------------------------------

print("\nTraining Gradient Boosting...")

gb = GradientBoostingRegressor(

    n_estimators=200,

    random_state=42

)

gb.fit(X_train, y_train)

print("Gradient Boosting Completed")

# -------------------------------------

print("\nTraining Extra Trees...")

et = ExtraTreesRegressor(

    n_estimators=200,

    random_state=42

)

et.fit(X_train, y_train)

print("Extra Trees Completed")

# =====================================
# Ensemble Learning
# =====================================

print("\nCreating Ensemble Model...")

ensemble_model = VotingRegressor(

    estimators=[

        ("Random Forest", rf),

        ("Gradient Boosting", gb),

        ("Extra Trees", et)

    ]

)

ensemble_model.fit(X_train, y_train)

print("Ensemble Model Training Completed")

# =====================================
# Model Prediction
# =====================================

predictions = ensemble_model.predict(X_test)

# =====================================
# Model Evaluation
# =====================================

r2 = r2_score(y_test, predictions)

mae = mean_absolute_error(y_test, predictions)

mse = mean_squared_error(y_test, predictions)

rmse = mse ** 0.5

print("\nModel Performance")
print("-------------------------------")
print("R2 Score :", round(r2,4))
print("MAE      :", round(mae,4))
print("MSE      :", round(mse,4))
print("RMSE     :", round(rmse,4))

# =====================================
# Feature Importance
# =====================================

importance = pd.DataFrame({

    "Feature": X.columns,

    "Importance": rf.feature_importances_

})

importance = importance.sort_values(

    by="Importance",

    ascending=False

)

print("\nTop Important Features")

print(importance)

# =====================================
# Save Pickle File
# =====================================

model_data = {

    "model": ensemble_model,

    "encoders": encoders,

    "features": list(X.columns)

}

with open("electricity_ensemble_model.pkl", "wb") as file:

    pickle.dump(model_data, file)

print("\n========================================")
print("electricity_ensemble_model.pkl Created Successfully")
print("========================================")