from dataclasses import dataclass, asdict
from typing import List, Optional

# OBSERVATION: What the agent sees (input from environment)

@dataclass
class Observation:
    """What the agent observes at each step"""
    
    ticket_id: str
    customer_text: str
    sentiment_score: float  # -1.0 (angry) to +1.0 (happy)
    customer_history: List[str]  # Previous tickets from this customer
    kb_articles: List[str]  # Top 3 relevant knowledge base articles
    urgency_flag: Optional[str] = None  # "Low", "Medium", "High"
    
    def __repr__(self):
        return f"Observation(ticket={self.ticket_id}, sentiment={self.sentiment_score})"
    
    def to_dict(self):
        return asdict(self)


# ACTION: What the agent decides to do (output from agent)

@dataclass
class Action:
    """The action the agent takes"""
    
    # Step 1: Categorize the ticket
    category: str  # "Billing", "Technical", "General", "Product_Request"
    
    # Step 2: Set urgency
    urgency: str  # "Low", "Medium", "High"
    
    # Step 3: Choose what to do with the ticket
    response_action: str  # "draft_response", "use_kb_article_1", "escalate_to_human", etc.
    
    # Step 4: If drafting a response, what do we write?
    draft_text: Optional[str] = None
    
    def __repr__(self):
        return f"Action(category={self.category}, action={self.response_action})"
    
    def to_dict(self):
        return asdict(self)


# REWARD: What score the agent gets

@dataclass
class Reward:
    """Feedback on how good the action was"""
    
    total_score: float  
    category_correct: bool
    response_quality: float  # 0.0 to 1.0
    escalation_correct: bool
    breakdown: str  # Human-readable explanation
    
    def __repr__(self):
        return f"Reward(score={self.total_score:.2f}, category={self.category_correct})"
    
    def to_dict(self):
        return asdict(self)


# INFO: Extra information about the environment state

@dataclass
class Info:
    """Extra info returned by the environment (optional but useful)"""
    
    episode_done: bool
    num_steps: int
    gold_category: str
    gold_urgency: str
    

if __name__ == "__main__":
    # Test: Create example objects
    obs = Observation(
        ticket_id="ticket_001",
        customer_text="I was charged twice!",
        sentiment_score=-0.5,
        customer_history=["Previous billing issue"],
        kb_articles=["How to request a refund", "Billing FAQ", "Invoice help"]
    )
    print("✓ Observation created:", obs)
    
    action = Action(
        category="Billing",
        urgency="High",
        response_action="draft_response",
        draft_text="I'm sorry this happened. Let me help you refund the extra charge."
    )
    print("✓ Action created:", action)
    
    reward = Reward(
        total_score=0.75,
        category_correct=True,
        response_quality=0.85,
        escalation_correct=True,
        breakdown="Category correct (+0.2), Response quality good (+0.35), No unnecessary escalation (+0.2)"
    )
    print("✓ Reward created:", reward)