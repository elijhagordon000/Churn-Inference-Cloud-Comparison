from fastapi import FastAPI
from inference.predict import predict_customer

app = FastAPI()


@app.post("/customer")
def predict_endpoint(customer: dict):

    probability, prediction = predict_customer(customer)

    return {
        "churn_probability": probability,
        "predicted_churn": prediction
    }