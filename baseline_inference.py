"""
Baseline Inference Script

This script:
1. Loads the environment
2. Creates dummy "agent" predictions (for testing)
3. Grades them
4. Reports scores for each task

In real usage, an actual LLM would be called here.
For now, we use simple rule-based predictions to test the grader.
"""

from environment import CustomerSupportEnv
from model import Action
from data import get_all_tickets
import json


def run_baseline(task_id: int) -> float:
    """
    Run baseline on a single task.
    Returns the average score across all tickets in that task.
    """
    
    env = CustomerSupportEnv(task_id=task_id)
    tickets = get_all_tickets(task_id)
    
    scores = []
    
    print(f"\n{'='*70}")
    print(f"Task {task_id}: Running {len(tickets)} tickets")
    print(f"{'='*70}")
    
    for ticket_idx, ticket in enumerate(tickets):
        # Reset to this ticket
        obs = env.reset()
        if obs is None:
            break
        
        # =========================================================
        # SIMPLE BASELINE: Use ground truth for testing
        # In reality, an agent (like GPT-4) would generate this
        # =========================================================
        
        if task_id == 1:
            # Task 1: Just predict category correctly (using gold)
            action = Action(
                category=ticket["category"],  # CHEATING: using gold
                urgency="Medium",
                response_action="draft_response",
                draft_text="How can I help?"
            )
        
        elif task_id == 2:
            # Task 2: Predict category + response (using gold)
            action = Action(
                category=ticket["category"],
                urgency="Medium",
                response_action="draft_response",
                draft_text=ticket.get("gold_response", "Thank you for reaching out.")
            )
        
        else:  # task_id == 3
            # Task 3: Full pipeline (category + escalation + response)
            if ticket.get("should_escalate", False):
                action = Action(
                    category=ticket["category"],
                    urgency="High",
                    response_action="escalate_to_human",
                    draft_text=None
                )
            else:
                action = Action(
                    category=ticket["category"],
                    urgency="Medium",
                    response_action="draft_response",
                    draft_text=ticket.get("gold_response", "Thank you for reaching out.")
                )
        
        # Step the environment
        reward, done, info = env.step(action)
        scores.append(reward.total_score)
        
        # Print result for this ticket
        print(f"\nTicket {ticket_idx + 1}: {ticket['id']}")
        print(f"  Action: {action.category} → {action.response_action}")
        print(f"  Score: {reward.total_score:.2f}")
        print(f"  Details: {reward.breakdown.split(chr(10))[0]}")
    
    avg_score = sum(scores) / len(scores) if scores else 0.0
    
    print(f"\n{'─'*70}")
    print(f"Task {task_id} Summary:")
    print(f"  Tickets processed: {len(scores)}")
    print(f"  Average score: {avg_score:.2f} / 1.00")
    print(f"  Scores: {[f'{s:.2f}' for s in scores]}")
    print(f"{'─'*70}")
    
    return avg_score


def main():
    """
    Run baseline on all 3 tasks and report final score.
    """
    
    print("\n" + "="*70)
    print("BASELINE INFERENCE - All Tasks")
    print("="*70)
    
    task_scores = {}
    
    for task_id in [1, 2, 3]:
        score = run_baseline(task_id)
        task_scores[task_id] = score
    
    # Final report
    print("\n" + "="*70)
    print("FINAL BASELINE REPORT")
    print("="*70)
    
    for task_id in [1, 2, 3]:
        difficulty = ["Easy", "Medium", "Hard"][task_id - 1]
        print(f"Task {task_id} ({difficulty}):  {task_scores[task_id]:.2f} / 1.00")
    
    final_score = sum(task_scores.values()) / len(task_scores)
    print(f"\nOverall Score: {final_score:.2f} / 1.00")
    
    print("="*70)
    
    # Save results to JSON
    results = {
        "task_1_easy": task_scores[1],
        "task_2_medium": task_scores[2],
        "task_3_hard": task_scores[3],
        "overall_score": final_score
    }
    
    with open("baseline_results.json", "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"✓ Results saved to baseline_results.json")
    
    return final_score


if __name__ == "__main__":
    final_score = main()
    print(f"\n✓ Baseline complete. Score: {final_score:.2f}")