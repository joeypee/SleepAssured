'use client';

import { useEffect, useState } from 'react';
import { getSleepPlan, performAdjustment, type SleepPlan } from '@/lib/api';
import { formatTime, formatDate, daysUntil, formatWindowHours } from '@/lib/utils';

interface SleepPlanProps {
  userId: number;
}

export default function SleepPlan({ userId }: SleepPlanProps) {
  const [plan, setPlan] = useState<SleepPlan | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [adjusting, setAdjusting] = useState(false);

  const loadPlan = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await getSleepPlan(userId);
      setPlan(data);
    } catch (err: any) {
      setError(err.message || 'Failed to load sleep plan');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadPlan();
  }, [userId]);

  const handleAdjust = async () => {
    if (!plan || plan.days_in_current_window < 7) {
      return;
    }

    try {
      setAdjusting(true);
      await performAdjustment(userId);
      await loadPlan(); // Reload to get updated plan
    } catch (err: any) {
      setError(err.message || 'Failed to perform adjustment');
    } finally {
      setAdjusting(false);
    }
  };

  if (loading) {
    return (
      <div className="sleep-plan loading">
        <p>Loading your sleep plan...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="sleep-plan error">
        <p>{error}</p>
        <button onClick={loadPlan}>Retry</button>
      </div>
    );
  }

  if (!plan) {
    return (
      <div className="sleep-plan">
        <p>No sleep plan available. Connect WHOOP to get started.</p>
      </div>
    );
  }

  const daysUntilAdjustment = daysUntil(plan.next_adjustment_date);
  const canAdjust = plan.days_in_current_window >= 7;

  return (
    <div className="sleep-plan">
      <div className="sleep-plan-header">
        <h2>Your Sleep Plan</h2>
        <div className="window-info">
          <span className="window-badge">{formatWindowHours(plan.window_hours)}</span>
          <span className="days-badge">Day {plan.days_in_current_window} of 7</span>
        </div>
      </div>

      <div className="sleep-times">
        <div className="time-card bedtime">
          <div className="time-label">Bedtime</div>
          <div className="time-value">{formatTime(plan.bedtime)}</div>
          <div className="time-date">{formatDate(plan.bedtime)}</div>
        </div>

        <div className="time-card wake-time">
          <div className="time-label">Wake Time</div>
          <div className="time-value">{formatTime(plan.wake_time)}</div>
          <div className="time-date">{formatDate(plan.wake_time)}</div>
        </div>
      </div>

      {canAdjust && (
        <div className="adjustment-section">
          <p className="adjustment-message">
            Ready for weekly adjustment! Your sleep efficiency has been tracked for 7 days.
          </p>
          <button
            onClick={handleAdjust}
            disabled={adjusting}
            className="adjust-button"
          >
            {adjusting ? 'Adjusting...' : 'Perform Adjustment'}
          </button>
        </div>
      )}

      {!canAdjust && plan.next_adjustment_date && (
        <div className="next-adjustment">
          <p>
            Next adjustment in <strong>{daysUntilAdjustment} days</strong>
          </p>
        </div>
      )}
    </div>
  );
}
