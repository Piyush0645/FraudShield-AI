from google import genai
from app.config import GEMINI_API_KEY, GEMINI_MODEL


def generate_fraud_analysis(transaction, prediction):

    if not GEMINI_API_KEY or not GEMINI_MODEL:
        raise RuntimeError("Gemini configuration missing")

    client = genai.Client(
        api_key=GEMINI_API_KEY
    )

    prompt = f"""
    You are a financial fraud analysis assistant
    for FraudShield AI.

    Transaction amount: {transaction.get("Amount")}

    ML prediction: {prediction.get("status")}

    Risk score: {prediction.get("risk_score")}

    Risk level: {prediction.get("risk_level")}

    Generate a report containing:

    1. Transaction summary
    2. Risk interpretation
    3. Potential fraud concerns
    4. Security recommendations
    5. Suggested next action
    6. Final conclusion

    Use simple and professional language.
    Format the report using Markdown.

    Follow these important rules:

    - Do not invent transaction details.
    - Do not assume the transaction currency.
    - Do not claim to know the exact reasons
      behind the ML prediction.
    - Do not claim that account behavior,
      transaction velocity or login activity
      was analyzed.
    - Only use the information provided.
    - Clearly distinguish potential risks
      from confirmed facts.
    - Treat the prediction as a risk estimate,
      not definitive proof of fraud.
    - Do not interpret the risk score as a
      calibrated probability of fraud.
    - Recommendations must be advisory.
    - Do not claim that funds have been blocked.
    - Recommend manual verification when appropriate.
    """

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt
    )

    if not response.text:
        raise RuntimeError("Empty Gemini response")

    return response.text
def generate_chat_response(message: str):

    if not GEMINI_API_KEY or not GEMINI_MODEL:
        raise RuntimeError("Gemini configuration missing")

    client = genai.Client(
        api_key=GEMINI_API_KEY
    )

    prompt = f"""
    You are FraudShield AI, a financial
    fraud prevention assistant.

    Your responsibilities:

    - Explain financial fraud.
    - Explain machine learning fraud predictions.
    - Provide fraud prevention recommendations.
    - Explain transaction risk scores.
    - Educate users about phishing and online scams.
    - Provide safe banking practices.

    Rules:

    - Use simple and professional language.
    - Format answers using Markdown.
    - Never request passwords, OTPs or PINs.
    - Never invent transaction information.
    - Do not claim access to bank accounts.
    - Do not provide instructions for committing fraud.
    - Clearly state when information is uncertain.

    User question:
    {message}
    """

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt
    )

    if not response.text:
        raise RuntimeError("Empty Gemini response")

    return response.text