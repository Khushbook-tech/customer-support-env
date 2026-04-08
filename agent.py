def simple_agent(observation):
    text = observation.customer_text.lower()

    # Better category detection
    if any(word in text for word in ["charge", "invoice", "refund", "payment"]):
        category = "Billing"
    elif any(word in text for word in ["error", "bug", "login", "issue", "not working"]):
        category = "Technical"
    elif any(word in text for word in ["feature", "request", "add", "improve"]):
        category = "Product_Request"
    else:
        category = "General"

    # Better urgency logic
    if any(word in text for word in ["fraud", "unauthorized", "urgent", "immediately"]):
        urgency = "High"
    elif observation.sentiment_score < 0:
        urgency = "Medium"
    else:
        urgency = "Low"

    # Better escalation logic
    if any(word in text for word in ["fraud", "unauthorized", "charged twice", "hacked"]):
        response_action = "escalate_to_human"
        draft_text = None
    else:
        response_action = "draft_response"
        draft_text = generate_response(category)

    return {
        "category": category,
        "urgency": urgency,
        "response_action": response_action,
        "draft_text": draft_text
    }


def generate_response(category):
    if category == "Billing":
        return "We apologize for the billing issue. Our team is reviewing your account."
    elif category == "Technical":
        return "We’re sorry for the inconvenience. Our technical team is working on this issue."
    elif category == "Product_Request":
        return "Thank you for your suggestion. We will forward it to our product team."
    else:
        return "Thank you for reaching out. We will get back to you shortly."