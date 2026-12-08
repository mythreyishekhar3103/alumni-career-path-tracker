
import streamlit as st
import pandas as pd
import joblib

# -----------------------------------------
# Page Config
# -----------------------------------------

st.set_page_config(
    page_title="Salary Predictor",
    page_icon="💰",
    layout="wide"
)

st.title("💰 Salary Predictor")

# -----------------------------------------
# Load Dataset
# -----------------------------------------

try:
    df = pd.read_csv("data/jobss.csv")

    required_columns = [
        "Role Category",
        "Industry",
        "Location"
    ]

    for column in required_columns:
        if column not in df.columns:
            st.error(f"Missing column in dataset: {column}")
            st.stop()

except Exception as e:
    st.error(f"Dataset loading error: {e}")
    st.stop()

# -----------------------------------------
# Load Models
# -----------------------------------------

try:
    model = joblib.load(
        "models/salary_predictor.pkl"
    )

    role_encoder = joblib.load(
        "models/role_encoder.pkl"
    )

    industry_encoder = joblib.load(
        "models/industry_encoder.pkl"
    )

    location_encoder = joblib.load(
        "models/location_encoder.pkl"
    )

except Exception as e:
    st.error(f"Model loading error: {e}")
    st.stop()

# -----------------------------------------
# User Inputs
# -----------------------------------------

st.subheader("Enter Details")

experience = st.slider(
    "Experience (Years)",
    min_value=0,
    max_value=20,
    value=2
)

# Clean Role Category options
role_options = (
    df["Role Category"]
    .dropna()
    .astype(str)
    .str.strip()
)

role_options = sorted(
    role_options[
        (role_options != "") &
        (role_options.str.len() <= 60)
    ].unique().tolist()
)

if not role_options:
    st.error("No valid role categories found in dataset.")
    st.stop()

role_category = st.selectbox(
    "Role Category",
    role_options
)

# Industry options
industry_options = sorted(
    df["Industry"]
    .dropna()
    .astype(str)
    .str.strip()
    .loc[lambda x: x != ""]
    .unique().tolist()
)

if not industry_options:
    st.error("No industry options found.")
    st.stop()

industry = st.selectbox(
    "Industry",
    industry_options
)

# Location options
location_options = sorted(
    df["Location"]
    .dropna()
    .astype(str)
    .str.strip()
    .loc[lambda x: x != ""]
    .unique().tolist()
)

if not location_options:
    st.error("No location options found.")
    st.stop()

location = st.selectbox(
    "Location",
    location_options
)

# -----------------------------------------
# Prediction
# -----------------------------------------

if st.button("Predict Salary"):

    try:

        # Encode categorical values
        role_value = role_encoder.transform(
            [role_category]
        )[0]

        industry_value = industry_encoder.transform(
            [industry]
        )[0]

        location_value = location_encoder.transform(
            [location]
        )[0]

        # Prepare model input
        input_data = pd.DataFrame(
            [[
                experience,
                role_value,
                industry_value,
                location_value
            ]],
            columns=[
                "Experience",
                "Role Category Encoded",
                "Industry Encoded",
                "Location Encoded"
            ]
        )

        # Predict salary
        salary = model.predict(input_data)[0]

        # Display result
        st.success(
            f"Estimated Salary: ₹ {salary:,.0f}"
        )

    except Exception as e:

        st.error(
            f"Prediction Error: {e}"
        )

# -----------------------------------------
# Footer
# -----------------------------------------

st.markdown("---")

st.caption(
    "Alumni Career Path Tracker | Salary Predictor"
)
