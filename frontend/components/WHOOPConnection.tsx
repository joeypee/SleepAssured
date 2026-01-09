'use client';

import { useEffect, useState } from 'react';
import { getWHOOPAuthUrl, handleWHOOPCallback, getUser, type WHOOPConnection, type User } from '@/lib/api';

interface WHOOPConnectionProps {
  userId: number;
  onConnected?: () => void;
}

export default function WHOOPConnection({ userId, onConnected }: WHOOPConnectionProps) {
  const [user, setUser] = useState<User | null>(null);
  const [connection, setConnection] = useState<WHOOPConnection | null>(null);
  const [loading, setLoading] = useState(true);
  const [connecting, setConnecting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadUser();
    // Check for OAuth callback
    const urlParams = new URLSearchParams(window.location.search);
    const code = urlParams.get('code');
    const state = urlParams.get('state');

    if (code && state) {
      handleCallback(code, state);
    }
  }, [userId]);

  const loadUser = async () => {
    try {
      const userData = await getUser(userId);
      setUser(userData);
      // Check if user has WHOOP connection (would need additional endpoint)
      // For now, we'll check on connect
    } catch (err: any) {
      setError(err.message || 'Failed to load user');
    } finally {
      setLoading(false);
    }
  };

  const handleCallback = async (code: string, state: string) => {
    try {
      setConnecting(true);
      setError(null);
      const result = await handleWHOOPCallback(code, state);
      setConnection(result.connection);
      
      // Clean URL
      window.history.replaceState({}, '', window.location.pathname);
      
      if (onConnected) {
        onConnected();
      }
    } catch (err: any) {
      setError(err.message || 'Failed to connect WHOOP');
    } finally {
      setConnecting(false);
    }
  };

  const handleConnect = async () => {
    try {
      setConnecting(true);
      setError(null);
      const { authorization_url } = await getWHOOPAuthUrl(userId);
      // Redirect to WHOOP authorization
      window.location.href = authorization_url;
    } catch (err: any) {
      setError(err.message || 'Failed to initiate connection');
      setConnecting(false);
    }
  };

  if (loading) {
    return (
      <div className="whoop-connection">
        <div className="loading-state">
          <p>Loading</p>
        </div>
      </div>
    );
  }

  if (connection || connecting) {
    return (
      <div className="whoop-connection connected">
        {connecting && !connection && (
          <div className="connecting">
            <p>Connecting to WHOOP...</p>
          </div>
        )}
        {connection && (
          <div className="connection-status">
            <div className="status-indicator connected"></div>
            <p>Connected to WHOOP</p>
            <p className="connection-date">
              Connected {new Date(connection.created_at).toLocaleDateString()}
            </p>
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="whoop-connection">
      {error && (
        <div className="error-message">
          <p>{error}</p>
        </div>
      )}
      
      <div className="connection-prompt">
        <h3>Connect WHOOP</h3>
        <p>
          Connect your WHOOP account to automatically track your sleep data.
          Your sleep measurements will be used to calculate your personalized CBT-I sleep plan.
        </p>
        <button
          onClick={handleConnect}
          disabled={connecting}
          className="connect-button"
        >
          {connecting ? 'Connecting...' : 'Connect WHOOP'}
        </button>
      </div>
    </div>
  );
}
