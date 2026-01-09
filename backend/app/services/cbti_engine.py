"""
CBT-I (Cognitive Behavioral Therapy for Insomnia) Engine

Deterministic, evidence-based rules for sleep restriction therapy.
No AI - just strict clinical protocols.
"""
from datetime import datetime, timedelta
from typing import Optional, List, Tuple


class CBTIEngine:
    """
    Deterministic CBT-I sleep restriction therapy engine.
    
    Based on evidence-based protocols:
    - Initial sleep window = average sleep duration + 30 min buffer
    - Minimum window: 5 hours
    - Maximum window: 8.5 hours
    - Target efficiency: 85%
    - Weekly adjustments based on efficiency
    """
    
    # Constants
    MIN_SLEEP_WINDOW_HOURS = 5.0
    MAX_SLEEP_WINDOW_HOURS = 8.5
    EFFICIENCY_TARGET = 0.85  # 85% sleep efficiency target
    ADJUSTMENT_DAYS = 7  # Weekly adjustments
    INITIAL_BUFFER_HOURS = 0.5  # 30 minutes buffer for initial window
    
    def calculate_initial_sleep_window(
        self,
        avg_sleep_duration_hours: float,
        preferred_wake_time: datetime
    ) -> Tuple[datetime, datetime]:
        """
        Calculate initial sleep window based on average sleep duration.
        
        Rules:
        - Window = average sleep duration + 30 minutes buffer
        - Minimum 5 hours, maximum 8.5 hours
        - Bedtime is calculated backwards from preferred wake time
        
        Args:
            avg_sleep_duration_hours: Average sleep duration over baseline period
            preferred_wake_time: User's preferred wake time (datetime)
            
        Returns:
            Tuple of (bedtime, wake_time)
        """
        # Calculate window: average sleep + buffer, clamped to min/max
        window_hours = min(
            max(
                avg_sleep_duration_hours + self.INITIAL_BUFFER_HOURS,
                self.MIN_SLEEP_WINDOW_HOURS
            ),
            self.MAX_SLEEP_WINDOW_HOURS
        )
        
        # Calculate bedtime: wake time minus window
        bedtime = preferred_wake_time - timedelta(hours=window_hours)
        
        return bedtime, preferred_wake_time
    
    def should_adjust_window(
        self,
        window_started_at: datetime,
        current_date: Optional[datetime] = None
    ) -> bool:
        """
        Check if sleep window should be adjusted (weekly check).
        
        Args:
            window_started_at: When current window was set
            current_date: Current date (defaults to now)
            
        Returns:
            True if adjustment is due (7+ days in current window)
        """
        if current_date is None:
            current_date = datetime.utcnow()
        
        days_in_window = (current_date - window_started_at).days
        return days_in_window >= self.ADJUSTMENT_DAYS
    
    def calculate_adjusted_window(
        self,
        current_window_hours: float,
        avg_efficiency_last_week: float
    ) -> float:
        """
        Calculate new sleep window based on sleep efficiency.
        
        Rules:
        - If efficiency >= 85% for 7 days: increase by 15-30 minutes
        - If efficiency < 85% but >= 75%: keep same window
        - If efficiency < 75%: decrease by 15-30 minutes (if above minimum)
        
        Args:
            current_window_hours: Current sleep window in hours
            avg_efficiency_last_week: Average sleep efficiency over last 7 days (0.0-1.0)
            
        Returns:
            New sleep window in hours
        """
        if avg_efficiency_last_week >= self.EFFICIENCY_TARGET:
            # Efficiency is good - increase window
            increase = 0.25  # 15 minutes
            new_window = min(
                current_window_hours + increase,
                self.MAX_SLEEP_WINDOW_HOURS
            )
        elif avg_efficiency_last_week >= 0.75:
            # Efficiency is acceptable - maintain current window
            new_window = current_window_hours
        else:
            # Efficiency is poor - decrease window (if above minimum)
            decrease = 0.25  # 15 minutes
            new_window = max(
                current_window_hours - decrease,
                self.MIN_SLEEP_WINDOW_HOURS
            )
        
        return new_window
    
    def calculate_average_efficiency(
        self,
        sleep_records: List[dict]
    ) -> float:
        """
        Calculate average sleep efficiency from sleep records.
        
        Args:
            sleep_records: List of dicts with 'efficiency' key (0.0-1.0)
            
        Returns:
            Average efficiency (0.0-1.0)
        """
        if not sleep_records:
            return 0.0
        
        efficiencies = [record.get('efficiency', 0.0) for record in sleep_records]
        return sum(efficiencies) / len(efficiencies)
    
    def calculate_average_duration(
        self,
        sleep_records: List[dict]
    ) -> float:
        """
        Calculate average sleep duration from sleep records.
        
        Args:
            sleep_records: List of dicts with 'duration_hours' key
            
        Returns:
            Average duration in hours
        """
        if not sleep_records:
            return 0.0
        
        durations = [record.get('duration_hours', 0.0) for record in sleep_records]
        return sum(durations) / len(durations)
    
    def get_adjustment_recommendation(
        self,
        current_window_hours: float,
        avg_efficiency: float,
        days_in_window: int
    ) -> dict:
        """
        Get recommendation for sleep window adjustment.
        
        Returns:
            Dict with 'should_adjust', 'new_window_hours', 'reason'
        """
        if days_in_window < self.ADJUSTMENT_DAYS:
            return {
                "should_adjust": False,
                "reason": f"Need {self.ADJUSTMENT_DAYS - days_in_window} more days in current window",
                "current_window_hours": current_window_hours
            }
        
        new_window = self.calculate_adjusted_window(current_window_hours, avg_efficiency)
        
        if new_window > current_window_hours:
            reason = f"Efficiency {avg_efficiency:.1%} >= {self.EFFICIENCY_TARGET:.0%} target - increasing window"
        elif new_window < current_window_hours:
            reason = f"Efficiency {avg_efficiency:.1%} < 75% - decreasing window"
        else:
            reason = f"Efficiency {avg_efficiency:.1%} acceptable - maintaining window"
        
        return {
            "should_adjust": True,
            "new_window_hours": new_window,
            "current_window_hours": current_window_hours,
            "reason": reason,
            "avg_efficiency": avg_efficiency
        }
