/**
 * API client for backend communication
 */

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
const API_V1 = `${API_URL}/api/v1`;

export interface SleepPlan {
  bedtime: string;
  wake_time: string;
  window_hours: number;
  days_in_current_window: number;
  next_adjustment_date: string | null;
}

export interface User {
  id: number;
  email: string;
  created_at: string;
  cbti_started_at: string | null;
  current_bedtime: string | null;
  current_wake_time: string | null;
  current_window_hours: number | null;
  window_started_at: string | null;
  preferred_wake_time_hour: number;
  preferred_wake_time_minute: number;
}

export interface WHOOPConnection {
  id: number;
  user_id: number;
  whoop_user_id: string | null;
  created_at: string;
  updated_at: string;
}

export interface CBTIAdjustment {
  id: number;
  user_id: number;
  adjustment_date: string;
  old_window_hours: number;
  new_window_hours: number;
  avg_efficiency: number;
  days_in_window: number;
  sleep_records_count: number;
  notes: string | null;
}

class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
    this.name = 'ApiError';
  }
}

async function fetchApi<T>(
  endpoint: string,
  options?: RequestInit
): Promise<T> {
  const response = await fetch(`${API_V1}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: response.statusText }));
    throw new ApiError(response.status, error.detail || 'Request failed');
  }

  return response.json();
}

// User endpoints
export async function createUser(email: string): Promise<User> {
  return fetchApi<User>('/users', {
    method: 'POST',
    body: JSON.stringify({ email }),
  });
}

export async function getUser(userId: number): Promise<User> {
  return fetchApi<User>(`/users/${userId}`);
}

// WHOOP OAuth endpoints
export async function getWHOOPAuthUrl(userId: number): Promise<{ authorization_url: string; state: string }> {
  return fetchApi<{ authorization_url: string; state: string }>(
    `/auth/whoop/authorize?user_id=${userId}`
  );
}

export async function handleWHOOPCallback(code: string, state: string): Promise<{ status: string; connection: WHOOPConnection }> {
  return fetchApi<{ status: string; connection: WHOOPConnection }>(
    `/auth/whoop/callback?code=${code}&state=${state}`
  );
}

// CBT-I endpoints
export async function getSleepPlan(userId: number): Promise<SleepPlan> {
  return fetchApi<SleepPlan>(`/cbti/plan?user_id=${userId}`);
}

export async function performAdjustment(userId: number): Promise<{
  status: string;
  old_window_hours: number;
  new_window_hours: number;
  avg_efficiency: number;
  adjustment: CBTIAdjustment;
}> {
  return fetchApi(`/cbti/adjust?user_id=${userId}`, {
    method: 'POST',
  });
}

export async function getAdjustmentHistory(userId: number): Promise<CBTIAdjustment[]> {
  return fetchApi<CBTIAdjustment[]>(`/cbti/adjustments?user_id=${userId}`);
}
