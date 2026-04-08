"""
Main Environment Class - This is the "game" that agents play
Implements the OpenEnv spec: reset(), step(), state()
"""

import json
from typing import Dict, Tuple, Optional
from model import Observation, Action, Reward, Info
from data import get_all_tickets
from grader import grade_action


class CustomerSupportEnv:
    """
    OpenEnv environment for customer support ticket triage.
    
    The agent's job: given a customer ticket, categorize it and decide how to respond.
    """
    
    def __init__(self, task_id: int = 1):
        """
        Initialize the environment.
        
        task_id: 1 (easy), 2 (medium), 3 (hard)
        """
        self.task_id = task_id
        self.tickets = get_all_tickets(task_id)
        self.current_ticket_idx = 0
        self.current_ticket = None
        self.current_observation = None
        self.episode_steps = 0
        self.episode_done = False
        self.total_reward = 0.0
        self.episode_history = []
        
        print(f"✓ Environment initialized for Task {task_id}")
        print(f"  Total tickets: {len(self.tickets)}")
    
    def reset(self) -> Observation:
        """
        Reset the environment: start a new ticket.
        
        Returns: Observation (what the agent sees)
        """
        if self.current_ticket_idx >= len(self.tickets):
            # We've gone through all tickets
            print(f"✓ All {len(self.tickets)} tickets processed!")
            return None
        
        # Load the next ticket
        self.current_ticket = self.tickets[self.current_ticket_idx]
        self.current_ticket_idx += 1
        self.episode_steps = 0
        self.episode_done = False
        self.total_reward = 0.0
        self.episode_history = []
        
        # Create observation
        self.current_observation = Observation(
            ticket_id=self.current_ticket["id"],
            customer_text=self.current_ticket["text"],
            sentiment_score=self.current_ticket["sentiment"],
            customer_history=self.current_ticket.get("history", []),
            kb_articles=self.current_ticket.get("kb_articles", []),
            urgency_flag=None  # Agent will set this
        )
        
        return self.current_observation
    
    def step(self, action: Action) -> Tuple[Reward, bool, Info]:
        """
        Process the agent's action on the current ticket.
        
        Args:
            action: The agent's decision
        
        Returns:
            reward: How good was the action?
            done: Is the episode over?
            info: Extra information
        """
        
        if self.current_ticket is None:
            raise RuntimeError("Must call reset() before step()")
        
        self.episode_steps += 1
        
        # Grade the action
        reward = grade_action(action, self.current_ticket, self.task_id)
        
        # Track history
        self.episode_history.append({
            "step": self.episode_steps,
            "action": action.to_dict(),
            "reward": reward.to_dict()
        })
        
        self.total_reward += reward.total_score
        
        # Episode is done after 1 action (each ticket = 1 decision)
        done = True
        
        # Create info
        info = Info(
            episode_done=done,
            num_steps=self.episode_steps,
            gold_category=self.current_ticket["category"],
            gold_urgency=self.current_ticket.get("urgency", "Unknown")
        )
        
        return reward, done, info
    
    def state(self) -> Dict:
        """
        Get the current state of the environment.
        Useful for debugging or analysis.
        
        Returns: Dictionary with all current info
        """
        if self.current_ticket is None:
            return {"status": "Not initialized. Call reset() first."}
        
        return {
            "ticket_id": self.current_ticket["id"],
            "ticket_text": self.current_ticket["text"],
            "sentiment": self.current_ticket["sentiment"],
            "gold_category": self.current_ticket["category"],
            "gold_urgency": self.current_ticket.get("urgency", "Unknown"),
            "episode_steps": self.episode_steps,
            "episode_done": self.episode_done,
            "total_reward_so_far": self.total_reward,
            "history": self.episode_history
        }
    
    def run_episode(self, verbose=False) -> Dict:
        """
        Convenience method: run one full episode (reset + step).
        For testing purposes.
        """
        obs = self.reset()
        if obs is None:
            return {"status": "No more tickets"}
        
        if verbose:
            print(f"\n--- New Episode ---")
            print(f"Ticket ID: {obs.ticket_id}")
            print(f"Text: {obs.customer_text[:80]}...")
            print(f"Sentiment: {obs.sentiment_score}")
        
        # For testing, we'll create a random action
        # In real usage, this would come from an agent
        action = Action(
            category=self.current_ticket["category"],  # Use gold for testing
            urgency=self.current_ticket.get("urgency", "Low"),
            response_action="draft_response",
            draft_text="Thank you for contacting us. How can I help?"
        )
        
        reward, done, info = self.step(action)
        
        if verbose:
            print(f"Reward: {reward.total_score:.2f}")
            print(f"Breakdown: {reward.breakdown}")
        
        return {
            "observation": obs.to_dict(),
            "action": action.to_dict(),
            "reward": reward.to_dict(),
            "info": {
                "episode_done": info.episode_done,
                "num_steps": info.num_steps,
                "gold_category": info.gold_category
            }
        }


if __name__ == "__main__":
    print("=" * 70)
    print("ENVIRONMENT TEST - Task 1 (Easy)")
    print("=" * 70)
    
    env = CustomerSupportEnv(task_id=1)
    
    # Run 2 episodes
    for episode_num in range(2):
        print(f"\n--- Episode {episode_num + 1} ---")
        result = env.run_episode(verbose=True)
    
    print("\n" + "=" * 70)
    print("ENVIRONMENT TEST - Task 2 (Medium)")
    print("=" * 70)
    
    env2 = CustomerSupportEnv(task_id=2)
    
    for episode_num in range(2):
        print(f"\n--- Episode {episode_num + 1} ---")
        obs = env2.reset()
        if obs:
            action = Action(
                category=env2.current_ticket["category"],
                urgency="Medium",
                response_action="draft_response",
                draft_text=env2.current_ticket.get("gold_response", "Thank you for reaching out.")
            )
            reward, done, info = env2.step(action)
            print(f"Reward: {reward.total_score:.2f}")
            print(f"Category correct: {reward.category_correct}")
            print(f"Response quality: {reward.response_quality:.2f}")