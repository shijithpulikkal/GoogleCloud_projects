import vertexai
from vertexai.generative_models import GenerativeModel

vertexai.init(
    project="finops-observatory",
    location="us-central1",
)

MODELS = [
    "gemini-3.8-flash",
    "gemini-3.7-flash",
    "gemini-3.6-flash",
]

for model_name in MODELS:
    print(f"\nTesting {model_name}")

    try:
        model = GenerativeModel(model_name)

        response = model.generate_content(
            "Say hello."
        )

        print("SUCCESS")
        print(response.text)

    except Exception as e:
        print("FAILED")
        print(e)