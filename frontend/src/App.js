import React, { useState, useEffect, useCallback } from 'react';
import TokenCard from './components/TokenCard';

function App() {
  const [tokens, setTokens] = useState([]);
  const [loading, setLoading] = useState(false);
  const [hasMore, setHasMore] = useState(true);
  const [userReactions, setUserReactions] = useState(() => {
    // Load from localStorage
    const saved = localStorage.getItem('coinReacts_userReactions');
    return saved ? JSON.parse(saved) : {};
  });

  const fetchTokens = useCallback(async (pageNum = 1, append = false) => {
    if (loading) return;

    setLoading(true);
    try {
      const response = await fetch(`http://localhost:8080/tokens?page=${pageNum}&limit=50`);
      const newTokens = await response.json();

      if (newTokens.length === 0) {
        setHasMore(false);
      } else {
        setTokens(prev => append ? [...prev, ...newTokens] : newTokens);
      }
    } catch (error) {
      console.error('Error fetching tokens:', error);
    } finally {
      setLoading(false);
    }
  }, [loading]);

  useEffect(() => {
    fetchTokens(1, false);
  }, [fetchTokens]);

  const handleScroll = useCallback(() => {
    if (window.innerHeight + document.documentElement.scrollTop
        >= document.documentElement.offsetHeight - 200 && hasMore && !loading) {
      const nextPage = Math.floor(tokens.length / 50) + 1;
      fetchTokens(nextPage, true);
    }
  }, [hasMore, loading, fetchTokens, tokens.length]);

  useEffect(() => {
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, [handleScroll]);

  const handleReaction = async (tokenId, reaction, remove = false) => {
    const tokenKey = tokenId.toString();
    const previousReaction = userReactions[tokenKey];

    // Check if user already reacted with this emoji
    if (previousReaction === reaction && !remove) {
      // Remove the reaction
      remove = true;
    }

    // Optimistic update
    setTokens(prev => prev.map(token => {
      if (token.id === tokenId) {
        const newToken = { ...token };

        // If removing current reaction
        if (remove && previousReaction === reaction) {
          newToken[`${reaction}_count`] = Math.max(0, newToken[`${reaction}_count`] - 1);
        }
        // If changing reaction (remove old, add new)
        else if (previousReaction && previousReaction !== reaction) {
          // Decrease old reaction count
          newToken[`${previousReaction}_count`] = Math.max(0, newToken[`${previousReaction}_count`] - 1);
          // Increase new reaction count
          newToken[`${reaction}_count`] = newToken[`${reaction}_count`] + 1;
        }
        // If first reaction
        else if (!previousReaction) {
          newToken[`${reaction}_count`] = newToken[`${reaction}_count`] + 1;
        }

        return newToken;
      }
      return token;
    }));

    // Update local storage
    const newUserReactions = { ...userReactions };
    if (remove && previousReaction === reaction) {
      delete newUserReactions[tokenKey];
    } else {
      newUserReactions[tokenKey] = reaction;
    }
    setUserReactions(newUserReactions);
    localStorage.setItem('coinReacts_userReactions', JSON.stringify(newUserReactions));

    try {
      const response = await fetch(`http://localhost:8080/tokens/react/${tokenId}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ reaction, remove, previousReaction })
      });

      if (!response.ok) {
        // Revert optimistic update on error
        setTokens(prev => prev.map(token => {
          if (token.id === tokenId) {
            // Simple revert - in production, you'd track the original state
            return token;
          }
          return token;
        }));
      }
    } catch (error) {
      console.error('Error reacting to token:', error);
      // Revert optimistic update on error
      setTokens(prev => prev.map(token => {
        if (token.id === tokenId) {
          // Simple revert
          return token;
        }
        return token;
      }));
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 text-white relative overflow-hidden">
      {/* Animated background elements */}
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute -top-40 -right-40 w-80 h-80 bg-cyan-500/10 rounded-full blur-3xl animate-pulse"></div>
        <div className="absolute top-1/2 -left-40 w-96 h-96 bg-blue-500/5 rounded-full blur-3xl animate-pulse" style={{animationDelay: '2s'}}></div>
        <div className="absolute -bottom-40 right-1/4 w-64 h-64 bg-purple-500/8 rounded-full blur-3xl animate-pulse" style={{animationDelay: '4s'}}></div>
        <div className="absolute top-1/4 right-1/3 w-72 h-72 bg-pink-500/6 rounded-full blur-3xl animate-pulse" style={{animationDelay: '6s'}}></div>
      </div>
      {/* Header */}
      <header className="sticky top-0 z-10 backdrop-blur-md bg-slate-900/90 border-b border-slate-700/50 shadow-lg">
        <div className="container mx-auto px-4 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <div className="w-12 h-12 bg-gradient-to-br from-cyan-500 to-blue-600 rounded-xl flex items-center justify-center shadow-lg">
                <span className="text-2xl">🚀</span>
              </div>
              <div>
                <h1 className="text-3xl font-bold bg-gradient-to-r from-cyan-400 to-blue-400 bg-clip-text text-transparent">
                  CoinReacts
                </h1>
                <p className="text-sm text-slate-400">Where Degens Decide</p>
              </div>
            </div>
            <div className="flex items-center space-x-6">
              <div className="flex items-center space-x-2">
                <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                <span className="text-sm text-slate-300 font-medium">🔥 Live BSC Tokens</span>
              </div>
              <div className="flex space-x-1">
                <div className="w-2 h-2 bg-cyan-400 rounded-full animate-pulse"></div>
                <div className="w-2 h-2 bg-blue-400 rounded-full animate-pulse" style={{animationDelay: '0.2s'}}></div>
                <div className="w-2 h-2 bg-purple-400 rounded-full animate-pulse" style={{animationDelay: '0.4s'}}></div>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-8">
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 2xl:grid-cols-6 gap-6">
          {tokens.map(token => (
            <TokenCard
              key={token.contract_address || token.id}
              token={token}
              onReaction={handleReaction}
              userReaction={userReactions[token.id?.toString()]}
            />
          ))}
        </div>

        {loading && (
          <div className="flex justify-center items-center py-12">
            <div className="flex items-center space-x-3">
              <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-accent"></div>
              <span className="text-gray-400">Loading more tokens...</span>
            </div>
          </div>
        )}

        {!hasMore && tokens.length > 0 && (
          <div className="text-center py-12">
            <div className="inline-flex items-center space-x-2 bg-gray-800/50 rounded-full px-6 py-3">
              <span className="text-gray-400">🔄</span>
              <span className="text-gray-400">Loading more tokens...</span>
            </div>
          </div>
        )}

        {tokens.length === 0 && !loading && (
          <div className="text-center py-12">
            <div className="text-gray-400 text-lg">No tokens found. Try refreshing the page.</div>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
