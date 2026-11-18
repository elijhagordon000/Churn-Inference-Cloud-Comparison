import pandas as pd
import joblib
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent


ct = joblib.load(PROJECT_ROOT / "models" / "preprocessor.joblib")


def preprocess_customer(customer):

    # One incoming customer -> one-row DataFrame
    features_df = pd.DataFrame([customer])



    features_df["TotalCharges"] = (
        features_df["TotalCharges"]
        .astype(str)
        .str.strip()
        .replace("", "0")
        .astype(float)
    )

    # These are not model features if they happen to be supplied
    features_df = features_df.drop(
        columns=["customerID", "Churn"],
        errors="ignore"
    )

 

    features_df["gender"] = features_df["gender"].replace({
        "Female": 0,
        "Male": 1
    })

    features_df["Partner"] = features_df["Partner"].replace({
        "No": 0,
        "Yes": 1
    })

    features_df["PhoneService"] = features_df["PhoneService"].replace({
        "No": 0,
        "Yes": 1
    })

    features_df["PaperlessBilling"] = features_df["PaperlessBilling"].replace({
        "No": 0,
        "Yes": 1
    })

    features_df["Dependents"] = features_df["Dependents"].replace({
        "No": 0,
        "Yes": 1
    })

    features_df["MultipleLines"] = features_df["MultipleLines"].replace({
        "No": 0,
        "No phone service": 0,
        "Yes": 1
    })


  

    internet_encode = pd.get_dummies(
        features_df["InternetService"],
        prefix="InternetService",
        dtype=int
    )

    internet_encode = internet_encode.rename(
        columns={
            "InternetService_Fiber optic":
            "InternetService_Fiber_optic"
        }
    )

    features_df = features_df.drop("InternetService", axis=1)
    features_df = pd.concat([features_df, internet_encode], axis=1)


    online_security_encode = pd.get_dummies(
        features_df["OnlineSecurity"],
        prefix="OnlineSecurity",
        dtype=int
    )

    online_security_encode = online_security_encode.rename(
        columns={
            "OnlineSecurity_No internet service":
            "OnlineSecurity_No_internet_service"
        }
    )

    features_df = features_df.drop("OnlineSecurity", axis=1)
    features_df = pd.concat(
        [features_df, online_security_encode],
        axis=1
    )


    online_backup_encode = pd.get_dummies(
        features_df["OnlineBackup"],
        prefix="OnlineBackup",
        dtype=int
    )

    online_backup_encode = online_backup_encode.rename(
        columns={
            "OnlineBackup_No internet service":
            "OnlineBackup_No_internet_service"
        }
    )

    features_df = features_df.drop("OnlineBackup", axis=1)
    features_df = pd.concat(
        [features_df, online_backup_encode],
        axis=1
    )


    device_protection_encode = pd.get_dummies(
        features_df["DeviceProtection"],
        prefix="DeviceProtection",
        dtype=int
    )

    device_protection_encode = device_protection_encode.rename(
        columns={
            "DeviceProtection_No internet service":
            "DeviceProtection_No_internet_service"
        }
    )

    features_df = features_df.drop("DeviceProtection", axis=1)
    features_df = pd.concat(
        [features_df, device_protection_encode],
        axis=1
    )


    tech_support_encode = pd.get_dummies(
        features_df["TechSupport"],
        prefix="TechSupport",
        dtype=int
    )

    tech_support_encode = tech_support_encode.rename(
        columns={
            "TechSupport_No internet service":
            "TechSupport_No_internet_service"
        }
    )

    features_df = features_df.drop("TechSupport", axis=1)
    features_df = pd.concat(
        [features_df, tech_support_encode],
        axis=1
    )


    streaming_tv_encode = pd.get_dummies(
        features_df["StreamingTV"],
        prefix="StreamingTV",
        dtype=int
    )

    streaming_tv_encode = streaming_tv_encode.rename(
        columns={
            "StreamingTV_No internet service":
            "StreamingTV_No_internet_service"
        }
    )

    features_df = features_df.drop("StreamingTV", axis=1)
    features_df = pd.concat(
        [features_df, streaming_tv_encode],
        axis=1
    )


    streaming_movies_encode = pd.get_dummies(
        features_df["StreamingMovies"],
        prefix="StreamingMovies",
        dtype=int
    )

    streaming_movies_encode = streaming_movies_encode.rename(
        columns={
            "StreamingMovies_No internet service":
            "StreamingMovies_No_internet_service"
        }
    )

    features_df = features_df.drop("StreamingMovies", axis=1)
    features_df = pd.concat(
        [features_df, streaming_movies_encode],
        axis=1
    )


    contract_encode = pd.get_dummies(
        features_df["Contract"],
        prefix="Contract",
        dtype=int
    )

    contract_encode = contract_encode.rename(
        columns={
            "Contract_Month-to-month": "Contract_Month_to_month",
            "Contract_One year": "Contract_One_year",
            "Contract_Two year": "Contract_Two_year"
        }
    )

    features_df = features_df.drop("Contract", axis=1)
    features_df = pd.concat(
        [features_df, contract_encode],
        axis=1
    )


    payment_method_encode = pd.get_dummies(
        features_df["PaymentMethod"],
        prefix="PaymentMethod",
        dtype=int
    )

    payment_method_encode = payment_method_encode.rename(
        columns={
            "PaymentMethod_Electronic check":
                "PaymentMethod_Electronic_check",

            "PaymentMethod_Mailed check":
                "PaymentMethod_Mailed_check",

            "PaymentMethod_Bank transfer (automatic)":
                "PaymentMethod_Bank_transfer_automatic",

            "PaymentMethod_Credit card (automatic)":
                "PaymentMethod_Credit_card_automatic"
        }
    )

    features_df = features_df.drop("PaymentMethod", axis=1)
    features_df = pd.concat(
        [features_df, payment_method_encode],
        axis=1
    )


    # Important inference step 
    # One customer only contains the dummy columns relevant
    # to that customer. Add all missing training columns as 0
    # and restore the exact training column order.

    features_df = features_df.reindex(
        columns=ct.feature_names_in_,
        fill_value=0
    )


   
    processed = ct.transform(features_df)

    processed_customer = pd.DataFrame(
        processed,
        columns=ct.get_feature_names_out()
    )

    return processed_customer


if __name__ == "__main__":

    customer = {
        "gender": "Male",
        "SeniorCitizen": 0,
        "Partner": "Yes",
        "Dependents": "No",
        "tenure": 24,
        "PhoneService": "Yes",
        "MultipleLines": "Yes",
        "InternetService": "Fiber optic",
        "OnlineSecurity": "No",
        "OnlineBackup": "Yes",
        "DeviceProtection": "No",
        "TechSupport": "No",
        "StreamingTV": "Yes",
        "StreamingMovies": "Yes",
        "Contract": "Month-to-month",
        "PaperlessBilling": "Yes",
        "PaymentMethod": "Electronic check",
        "MonthlyCharges": 79.50,
        "TotalCharges": "1908.00"
    }

    processed_customer = preprocess_customer(customer)

    print(processed_customer)
    print("Shape:", processed_customer.shape)
    print("Columns:", processed_customer.columns.tolist())