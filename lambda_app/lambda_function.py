from inference.predict import predict_customer
import json

def handler(event, context):
    # print("Received event:", event)
    body = event["body"]


    customer = json.loads(body)

    probability, prediction = predict_customer(customer)

    return{
        "statusCode":200,
        "body": json.dumps({
            "churn_probability":probability,
            "predicted_churn": prediction
        })
    }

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
    event = {
    "body": json.dumps(customer)
    }
    result = handler(event,None)

    print("result",result)

    