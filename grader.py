"""
Grader: Scores how good the agent's action was
This is where you define the rules for what counts as correct.
"""

from model import Action, Reward
from typing import Dict

# TASK 1: EASY - Categorization only

def grade_easy_task(action: Action, ticket: Dict) -> Reward:
    """
    Task 1 (Easy): Just categorize the ticket correctly.
    Gold answer is in ticket['category']
    """
    
    is_correct = action.category == ticket["category"]
    score = 1.0 if is_correct else 0.0
    
    breakdown = (
        f"Category: {action.category} vs Gold: {ticket['category']} → "
        f"{'✓ Correct' if is_correct else '✗ Wrong'}"
    )
    
    return Reward(
        total_score=score,
        category_correct=is_correct,
        response_quality=0.0,  # Not graded in easy task
        escalation_correct=True,  # Not applicable
        breakdown=breakdown
    )


# TASK 2: MEDIUM - Category + Response Quality

def simple_response_similarity(draft: str, gold: str) -> float:
    """
    Simple similarity: count matching words.
    In a real system, you'd use embeddings, but this works for a demo.
    """
    if not draft or not gold:
        return 0.0
    
    draft_words = set(draft.lower().split())
    gold_words = set(gold.lower().split())
    
    if len(gold_words) == 0:
        return 0.0
    
    # Jaccard similarity: overlap / union
    overlap = len(draft_words & gold_words)
    union = len(draft_words | gold_words)
    
    similarity = overlap / union if union > 0 else 0.0
    return min(1.0, similarity)  # Cap at 1.0


def grade_medium_task(action: Action, ticket: Dict) -> Reward:
    """
    Task 2 (Medium): Categorize correctly AND draft a good response.
    """
    
    # Part 1: Is the category correct?
    category_correct = action.category == ticket["category"]
    category_score = 1.0 if category_correct else 0.0
    
    # Part 2: Is the response good?
    # If the agent escalated instead of drafting, score 0 on response
    if action.response_action == "escalate_to_human":
        response_quality = 0.0
        draft_text = "(escalated, no response)"
    else:
        response_quality = simple_response_similarity(
            action.draft_text or "",
            ticket.get("gold_response", "")
        )
        draft_text = action.draft_text or "(empty)"
    
    # Weighted average
    total_score = (0.4 * category_score) + (0.6 * response_quality)
    
    breakdown = (
        f"Category: {action.category} vs Gold: {ticket['category']} → {category_score:.2f}\n"
        f"Response Quality: {response_quality:.2f}\n"
        f"Draft: '{draft_text[:50]}...'\n"
        f"Total: {total_score:.2f}"
    )
    
    return Reward(
        total_score=total_score,
        category_correct=category_correct,
        response_quality=response_quality,
        escalation_correct=True,  # Not graded in medium
        breakdown=breakdown
    )


# TASK 3: HARD - Category + Response + Escalation Decision

def grade_hard_task(action: Action, ticket: Dict) -> Reward:
    """
    Task 3 (Hard): Full resolution - category, response/KB choice, escalation decision.
    """
    
    # Part 1: Category correct?
    category_correct = action.category == ticket["category"]
    category_score = 1.0 if category_correct else 0.0
    
    # Part 2: Response quality (or KB choice, or escalation)
    response_quality = 0.0
    if action.response_action == "draft_response":
        response_quality = simple_response_similarity(
            action.draft_text or "",
            ticket.get("gold_response", "")
        )
    elif action.response_action.startswith("use_kb_article"):
        # If they use a KB article, give partial credit
        response_quality = 0.5
    elif action.response_action == "escalate_to_human":
        # If they escalate (and it's needed), that's also "good"
        response_quality = 0.7
    
    # Part 3: Escalation decision correctness
    should_escalate = ticket.get("should_escalate", False)
    did_escalate = action.response_action == "escalate_to_human"
    escalation_correct = (should_escalate == did_escalate)
    escalation_score = 1.0 if escalation_correct else 0.0
    
    # Weighted total
    total_score = (
        (0.25 * category_score) +
        (0.35 * response_quality) +
        (0.40 * escalation_score)
    )
    
    breakdown = (
        f"Category: {action.category} vs {ticket['category']} → {category_score:.2f}\n"
        f"Response Quality: {response_quality:.2f}\n"
        f"Escalation: should_escalate={should_escalate}, did_escalate={did_escalate} → {escalation_score:.2f}\n"
        f"Total: {total_score:.2f}"
    )
    
    return Reward(
        total_score=total_score,
        category_correct=category_correct,
        response_quality=response_quality,
        escalation_correct=escalation_correct,
        breakdown=breakdown
    )


# Main grader dispatcher

def grade_action(action: Action, ticket: Dict, task_id: int) -> Reward:
    """
    Main function: grade an action based on the task.
    
    task_id: 1 (easy), 2 (medium), 3 (hard)
    """
    if task_id == 1:
        return grade_easy_task(action, ticket)
    elif task_id == 2:
        return grade_medium_task(action, ticket)
    elif task_id == 3:
        return grade_hard_task(action, ticket)
    else:
        raise ValueError(f"Invalid task_id: {task_id}")


# Test the grader

if __name__ == "__main__":
    # Test case 1: Easy task - correct category
    print("=" * 60)
    print("TEST 1: Easy task - correct categorization")
    print("=" * 60)
    ticket_easy = {
        "id": "ticket_001",
        "category": "Billing",
        "text": "I was charged twice!"
    }
    action_easy = Action(
        category="Billing",
        urgency="High",
        response_action="draft_response",
        draft_text="I'll help you with that."
    )
    reward = grade_easy_task(action_easy, ticket_easy)
    print(f"Score: {reward.total_score}")
    print(f"Breakdown:\n{reward.breakdown}\n")
    
    # Test case 2: Easy task - wrong category
    print("=" * 60)
    print("TEST 2: Easy task - wrong categorization")
    print("=" * 60)
    action_wrong = Action(
        category="Technical",  # WRONG!
        urgency="High",
        response_action="draft_response",
        draft_text="I'll help you with that."
    )
    reward = grade_easy_task(action_wrong, ticket_easy)
    print(f"Score: {reward.total_score}")
    print(f"Breakdown:\n{reward.breakdown}\n")
    
    # Test case 3: Medium task
    print("=" * 60)
    print("TEST 3: Medium task - category + response")
    print("=" * 60)
    ticket_medium = {
        "id": "ticket_101",
        "category": "Billing",
        "gold_response": "I apologize for the confusion. Let me review your account and verify those line items."
    }
    action_medium = Action(
        category="Billing",  # Correct
        urgency="Medium",
        response_action="draft_response",
        draft_text="I apologize for the confusion. Let me review your account."  # Similar
    )
    reward = grade_medium_task(action_medium, ticket_medium)
    print(f"Score: {reward.total_score:.2f}")
    print(f"Breakdown:\n{reward.breakdown}\n")
    
    # Test case 4: Hard task - escalation needed
    print("=" * 60)
    print("TEST 4: Hard task - escalation decision")
    print("=" * 60)
    ticket_hard = {
        "id": "ticket_201",
        "category": "Billing",
        "should_escalate": True,
        "gold_response": None,
    }
    action_escalate = Action(
        category="Billing",  # Correct
        urgency="High",
        response_action="escalate_to_human"  # Correct decision!
    )
    reward = grade_hard_task(action_escalate, ticket_hard)
    print(f"Score: {reward.total_score:.2f}")
    print(f"Breakdown:\n{reward.breakdown}\n")