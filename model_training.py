
# STEP 1: Import Libraries

import pandas as pd
import numpy as np
import joblib

from sklearn.model_selection import train_test_split

from sklearn.preprocessing import StandardScaler
from sklearn.preprocessing import OneHotEncoder

from sklearn.compose import ColumnTransformer

from sklearn.pipeline import Pipeline

from sklearn.linear_model import LinearRegression

from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_squared_error
from sklearn.metrics import r2_score


# STEP 2: Load Dataset

df = pd.read_csv("insurance.csv")

print("Dataset Shape:", df.shape)

print(df.head())


# STEP 3: Separate Input and Target

x = df.drop(columns=["charges"])

y = df["charges"]


# STEP 4: Numerical and Categorical Columns

num_col = ["age", "bmi", "children"]

cat_col = ["sex", "smoker", "region"]


# STEP 5: Preprocessing

preprocessor = ColumnTransformer(

    transformers=[

        ("num", StandardScaler(), num_col),

        ("cat", OneHotEncoder(handle_unknown="ignore"), cat_col)

    ]

)


# STEP 6: Train Test Split

x_train, x_test, y_train, y_test = train_test_split(

    x,
    y,
    test_size=0.2,
    random_state=42

)


# STEP 7: Create Pipeline

model = Pipeline(

    steps=[

        ("preprocessor", preprocessor),

        ("regressor", LinearRegression())

    ]

)


# STEP 8: Train Model

model.fit(x_train, y_train)

print("Model Training Completed!")


# STEP 9: Prediction

y_pred = model.predict(x_test)


# STEP 10: Model Evaluation

mae = mean_absolute_error(y_test, y_pred)

mse = mean_squared_error(y_test, y_pred)

rmse = np.sqrt(mse)

r2 = r2_score(y_test, y_pred)


print("\nModel Evaluation")

print("MAE:", mae)

print("MSE:", mse)

print("RMSE:", rmse)

print("R2 Score:", r2)


# STEP 11: Save Model

joblib.dump(model, "lr_model.pkl")

print("\nModel Saved Successfully!")
