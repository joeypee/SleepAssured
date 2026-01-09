'use client';

import { useState, useEffect } from 'react';
import SleepPlan from '@/components/SleepPlan';
import WHOOPConnection from '@/components/WHOOPConnection';
import { getUser, type User } from '@/lib/api';

// Temporary: In production, get user from auth/session
const DEFAULT_USER_ID = 1;

export default function Home() {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [userId, setUserId] = useState<number | null>(null);

  useEffect(() => {
    initializeUser();
  }, []);

  const initializeUser = async () => {
    try {
      setLoading(true);
      // Just try to get the existing user - don't try to create
      const userData = await getUser(DEFAULT_USER_ID);
      setUser(userData);
      setUserId(userData.id);
    } catch (err: any) {
      // If user doesn't exist, show a simple message instead of blocking
      if (err.status === 404) {
        setError('User not found. Please create a user via the API first.');
      } else {
        setError(err.message || 'Failed to load user');
      }
    } finally {
      setLoading(false);
    }
  };

  const handleWHOOPConnected = () => {
    // Reload user data after WHOOP connection
    if (userId) {
      getUser(userId).then(setUser).catch(console.error);
    }
  };

  if (loading) {
    return (
      <main className="container">
        <div className="loading-state">
          <p>Loading...</p>
        </div>
      </main>
    );
  }

  if (error) {
    return (
      <main className="container">
        <div className="error-state">
          <h1>SleepAssured</h1>
          <p>{error}</p>
          <button onClick={initializeUser}>Retry</button>
        </div>
      </main>
    );
  }

  return (
    <main className="container">
      <header className="app-header">
        <h1>SleepAssured</h1>
        <p className="subtitle">CBT-I Sleep Therapy</p>
      </header>

      {userId && (
        <>
          <WHOOPConnection userId={userId} onConnected={handleWHOOPConnected} />
          <SleepPlan userId={userId} />
        </>
      )}

      <footer className="app-footer">
        <p>Evidence-based sleep restriction therapy</p>
      </footer>
    </main>
  );
}
