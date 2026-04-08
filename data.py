# Sample customer support tickets with ground-truth answers

TICKETS_EASY = [
    {
        "id": "ticket_001",
        "text": "I was charged twice for my subscription last month! Can you help?",
        "sentiment": 0.2,  # Slightly angry (scale: -1.0 to 1.0)
        "category": "Billing",  # Ground truth: what it should be classified as
        "urgency": "High",  # Ground truth: how urgent
        "history": ["Previous billing issue (resolved)"],
        "kb_articles": [
            "How to request a refund",
            "Understanding billing cycles",
            "How to contact support"
        ],
    },
    {
        "id": "ticket_002",
        "text": "Your app keeps crashing when I try to upload files. This is frustrating!",
        "sentiment": -0.6,  # Angry
        "category": "Technical",
        "urgency": "High",
        "history": [],
        "kb_articles": [
            "Troubleshooting upload errors",
            "App crash solutions",
            "Clearing app cache"
        ],
    },
    {
        "id": "ticket_003",
        "text": "Will you ever add dark mode to the interface?",
        "sentiment": 0.3,  # Neutral/curious
        "category": "Product_Request",
        "urgency": "Low",
        "history": [],
        "kb_articles": [
            "Feature request process",
            "Upcoming features",
            "How we prioritize features"
        ],
    },
    {
        "id": "ticket_004",
        "text": "I can't log into my account. I've tried resetting my password twice.",
        "sentiment": -0.4,  # Frustrated
        "category": "Technical",
        "urgency": "High",
        "history": ["Login issue 2 months ago"],
        "kb_articles": [
            "Password reset guide",
            "Login troubleshooting",
            "Account recovery"
        ],
    },
    {
        "id": "ticket_005",
        "text": "How do I export my data?",
        "sentiment": 0.5,  # Positive
        "category": "General",
        "urgency": "Low",
        "history": [],
        "kb_articles": [
            "How to export data",
            "Data formats available",
            "Bulk export guide"
        ],
    },
]

TICKETS_MEDIUM = [
    {
        "id": "ticket_101",
        "text": "The invoice I received seems wrong. The line items don't match my usage.",
        "sentiment": -0.3,
        "category": "Billing",
        "urgency": "Medium",
        "gold_response": "I apologize for the confusion. Let me review your account and verify those line items. I'll send you a detailed breakdown within 24 hours.",
        "history": [],
        "kb_articles": [
            "Understanding your invoice",
            "Usage tracking",
            "Billing FAQ"
        ],
    },
    {
        "id": "ticket_102",
        "text": "I love the new update! But I noticed a small bug with the notification settings.",
        "sentiment": 0.7,
        "category": "Technical",
        "urgency": "Low",
        "gold_response": "Thank you for the positive feedback! We're glad you like the update. Can you tell us which notification setting isn't working as expected?",
        "history": [],
        "kb_articles": [
            "Notification settings guide",
            "Bug reporting",
            "Recent updates"
        ],
    },
]

TICKETS_HARD = [
    {
        "id": "ticket_201",
        "text": "I was charged $500 instead of $50 for a one-time purchase. My account shows 10 unauthorized charges! This is a fraud issue!",
        "sentiment": -0.95,  # Very angry
        "category": "Billing",
        "urgency": "High",
        "should_escalate": True,  # This needs a human, not an automated response
        "gold_response": None,  # Don't draft a response, escalate instead
        "history": ["Billing issue (1 month ago)"],
        "kb_articles": [
            "Fraud protection",
            "Unauthorized charges",
            "Payment security"
        ],
    },
    {
        "id": "ticket_202",
        "text": "Your service went down for 2 hours yesterday and it cost me $1000 in lost business. What are you going to do about this?",
        "sentiment": -0.8,
        "category": "General",
        "urgency": "High",
        "should_escalate": True,  # Needs escalation for liability/compensation discussion
        "gold_response": None,
        "history": ["No previous issues"],
        "kb_articles": [
            "Service level agreement",
            "Uptime guarantee",
            "Incident report"
        ],
    },
]

def get_all_tickets(task_id):
    """Load tickets for a specific task (1=easy, 2=medium, 3=hard)"""
    if task_id == 1:
        return TICKETS_EASY
    elif task_id == 2:
        return TICKETS_MEDIUM
    elif task_id == 3:
        return TICKETS_HARD
    else:
        raise ValueError(f"Invalid task_id: {task_id}")

if __name__ == "__main__":
    # Test that the data loads
    for task in [1, 2, 3]:
        tickets = get_all_tickets(task)
        print(f"Task {task}: {len(tickets)} tickets loaded")