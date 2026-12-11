import torch
from pathlib import Path

from .preprocess import preprocess_customer


PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = PROJECT_ROOT / "models" / "churn_model.pt"


# Same architecture used during training
model = torch.nn.Sequential(
    torch.nn.Linear(38, 64),
    torch.nn.ReLU(),
    torch.nn.Linear(64, 1)
)


# Load already-trained weights
model.load_state_dict(
    torch.load(MODEL_PATH, map_location="cpu")
)

model.eval()

def predict_customer(customer):
    
    # Raw customer -> 38 processed features
    processed_customer = preprocess_customer(customer)

    # Pandas DataFrame -> PyTorch tensor
    customer_tensor = torch.tensor(
        processed_customer.values,
        dtype=torch.float32
    )

    # Run inference
    with torch.no_grad():

        output = model(customer_tensor)

        probability = torch.sigmoid(output)

        prediction = (probability >= 0.5).int()

    return probability.item(), prediction.item()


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

    probability, prediction = predict_customer(customer)

    print("Churn probability:", probability)
    print("Predicted churn:", prediction)