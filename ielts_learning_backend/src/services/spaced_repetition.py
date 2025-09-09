from datetime import datetime, timedelta
from typing import Tuple
import math

class SpacedRepetitionService:
    """
    Implementation of SM-2 algorithm for spaced repetition
    """
    
    def __init__(self):
        self.default_ease_factor = 2.5
        self.minimum_ease_factor = 1.3
        self.initial_interval = 1
        self.second_interval = 6
    
    def calculate_next_review(self, ease_factor: float, interval: int, 
                            repetitions: int, quality: int) -> Tuple[float, int, int, datetime]:
        """
        Calculate next review parameters using SM-2 algorithm
        
        Args:
            ease_factor: Current ease factor (≥1.3)
            interval: Current interval in days
            repetitions: Number of successful repetitions
            quality: Quality of response (0-5)
                0: Complete blackout
                1: Incorrect response; correct one remembered
                2: Incorrect response; correct one seemed easy to recall
                3: Correct response recalled with serious difficulty
                4: Correct response after a hesitation
                5: Perfect response
        
        Returns:
            Tuple of (new_ease_factor, new_interval, new_repetitions, next_review_date)
        """
        
        # If quality < 3, reset repetitions and interval
        if quality < 3:
            repetitions = 0
            interval = self.initial_interval
        else:
            # Calculate new interval
            if repetitions == 0:
                interval = self.initial_interval
            elif repetitions == 1:
                interval = self.second_interval
            else:
                interval = round(interval * ease_factor)
            
            repetitions += 1
        
        # Update ease factor
        ease_factor = ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
        ease_factor = max(self.minimum_ease_factor, ease_factor)
        
        # Calculate next review date
        next_review_date = datetime.now() + timedelta(days=interval)
        
        return ease_factor, interval, repetitions, next_review_date
    
    def quality_from_accuracy_and_time(self, is_correct: bool, 
                                     response_time: int, 
                                     difficulty: int = 3) -> int:
        """
        Convert accuracy and response time to SM-2 quality score
        
        Args:
            is_correct: Whether the answer was correct
            response_time: Time taken to answer in seconds
            difficulty: Question difficulty (1-5)
        
        Returns:
            Quality score (0-5)
        """
        if not is_correct:
            return 1  # Incorrect response
        
        # Base quality for correct answer
        base_quality = 3
        
        # Adjust based on response time
        if response_time <= 5:
            time_bonus = 2  # Very fast
        elif response_time <= 15:
            time_bonus = 1  # Fast
        elif response_time <= 30:
            time_bonus = 0  # Normal
        elif response_time <= 60:
            time_bonus = -1  # Slow
        else:
            time_bonus = -2  # Very slow
        
        # Adjust based on difficulty
        difficulty_adjustment = (difficulty - 3) * 0.5
        
        quality = base_quality + time_bonus - difficulty_adjustment
        
        # Ensure quality is within valid range
        return max(0, min(5, round(quality)))
    
    def get_review_priority(self, next_review_date: datetime, 
                          ease_factor: float, 
                          repetitions: int) -> float:
        """
        Calculate priority score for review scheduling
        Higher score = higher priority
        
        Args:
            next_review_date: When the item is due for review
            ease_factor: Current ease factor
            repetitions: Number of successful repetitions
        
        Returns:
            Priority score (higher = more urgent)
        """
        now = datetime.now()
        days_overdue = (now - next_review_date).days
        
        # Base priority from being overdue
        overdue_priority = max(0, days_overdue) * 10
        
        # Priority from low ease factor (difficult items)
        ease_priority = (3.0 - ease_factor) * 5
        
        # Priority from low repetitions (new items)
        repetition_priority = max(0, 5 - repetitions) * 2
        
        total_priority = overdue_priority + ease_priority + repetition_priority
        
        return total_priority
    
    def should_review_today(self, next_review_date: datetime) -> bool:
        """
        Check if an item should be reviewed today
        """
        return datetime.now().date() >= next_review_date.date()
    
    def get_retention_rate(self, ease_factor: float, days_since_review: int) -> float:
        """
        Estimate retention rate based on ease factor and time elapsed
        
        Args:
            ease_factor: Current ease factor
            days_since_review: Days since last review
        
        Returns:
            Estimated retention rate (0.0 - 1.0)
        """
        # Forgetting curve approximation
        # R(t) = e^(-t/S) where S is stability related to ease factor
        stability = ease_factor * 10  # Convert ease factor to stability days
        retention_rate = math.exp(-days_since_review / stability)
        
        return max(0.0, min(1.0, retention_rate))
    
    def optimize_review_schedule(self, items: list, max_reviews_per_day: int = 50) -> list:
        """
        Optimize review schedule to maximize learning efficiency
        
        Args:
            items: List of items with review data
            max_reviews_per_day: Maximum number of reviews per day
        
        Returns:
            Optimized list of items to review today
        """
        # Calculate priority for each item
        prioritized_items = []
        
        for item in items:
            if self.should_review_today(item.next_review_date):
                priority = self.get_review_priority(
                    item.next_review_date,
                    item.ease_factor,
                    item.repetitions
                )
                prioritized_items.append((priority, item))
        
        # Sort by priority (highest first)
        prioritized_items.sort(key=lambda x: x[0], reverse=True)
        
        # Return top items up to daily limit
        return [item for _, item in prioritized_items[:max_reviews_per_day]]
    
    def get_learning_stats(self, user_progress_data: list) -> dict:
        """
        Calculate learning statistics for a user
        
        Args:
            user_progress_data: List of user progress records
        
        Returns:
            Dictionary with learning statistics
        """
        if not user_progress_data:
            return {
                'total_items': 0,
                'items_learned': 0,
                'average_ease_factor': 0,
                'retention_rate': 0,
                'items_due_today': 0
            }
        
        total_items = len(user_progress_data)
        items_learned = sum(1 for item in user_progress_data if item.repetitions >= 3)
        
        ease_factors = [item.ease_factor for item in user_progress_data]
        average_ease_factor = sum(ease_factors) / len(ease_factors)
        
        # Calculate overall retention rate
        now = datetime.now()
        retention_rates = []
        
        for item in user_progress_data:
            if item.last_attempt_at:
                days_since = (now - item.last_attempt_at).days
                retention = self.get_retention_rate(item.ease_factor, days_since)
                retention_rates.append(retention)
        
        average_retention = sum(retention_rates) / len(retention_rates) if retention_rates else 0
        
        items_due_today = sum(1 for item in user_progress_data 
                            if self.should_review_today(item.next_review_date))
        
        return {
            'total_items': total_items,
            'items_learned': items_learned,
            'learning_percentage': (items_learned / total_items) * 100 if total_items > 0 else 0,
            'average_ease_factor': round(average_ease_factor, 2),
            'retention_rate': round(average_retention * 100, 1),
            'items_due_today': items_due_today,
            'mastery_level': self.calculate_mastery_level(items_learned, total_items, average_ease_factor)
        }
    
    def calculate_mastery_level(self, items_learned: int, total_items: int, 
                              average_ease_factor: float) -> str:
        """
        Calculate overall mastery level
        """
        if total_items == 0:
            return "Beginner"
        
        learning_percentage = (items_learned / total_items) * 100
        
        if learning_percentage >= 90 and average_ease_factor >= 2.8:
            return "Expert"
        elif learning_percentage >= 75 and average_ease_factor >= 2.5:
            return "Advanced"
        elif learning_percentage >= 50 and average_ease_factor >= 2.2:
            return "Intermediate"
        elif learning_percentage >= 25:
            return "Elementary"
        else:
            return "Beginner"

