import React from 'react';

const TokenCard = ({ token, onReaction, userReaction }) => {

  const handleReaction = (reaction) => {
    onReaction(token.id, reaction);
  };

  const getReactionButtonClass = (reaction) => {
    const baseClass = "flex items-center justify-center w-10 h-10 rounded-full transition-all duration-200 hover:scale-110 active:scale-95";
    if (userReaction === reaction) {
      return `${baseClass} bg-cyan-500/20 ring-2 ring-cyan-400 shadow-lg shadow-cyan-500/30`;
    }
    return `${baseClass} hover:bg-slate-700/50`;
  };

  return (
    <div className="bg-slate-800/50 backdrop-blur-sm rounded-2xl p-6 w-52 h-64 flex flex-col items-center justify-center transition-all duration-300 hover:shadow-2xl hover:shadow-cyan-500/20 hover:scale-105 border border-slate-700/50 hover:border-cyan-500/30 group">
      {/* Logo */}
      <div className="w-20 h-20 mb-4 flex items-center justify-center">
        <img
          src={token.logo_url}
          alt={token.name}
          className="w-full h-full object-contain rounded-full border-2 border-cyan-500/30 group-hover:border-cyan-400/50 transition-colors"
          onError={(e) => {
            e.target.src = 'https://via.placeholder.com/80x80/334155/06b6d4?text=?';
          }}
        />
      </div>

      {/* Ticker */}
      <div className="text-center mb-4">
        <p className="text-lg font-bold text-white truncate w-full group-hover:text-cyan-300 transition-colors">
          {token.symbol}
        </p>
        <p className="text-sm text-slate-400 truncate w-full">
          {token.name}
        </p>
      </div>

      {/* Reaction Buttons with Counts */}
      <div className="flex justify-center space-x-3">
        <div className="flex flex-col items-center space-y-1">
          <button
            onClick={() => handleReaction('fire')}
            className={`${getReactionButtonClass('fire')} hover:scale-110 transition-transform`}
            title="Hyped"
          >
            🔥
          </button>
          <span className="text-xs text-slate-400 font-medium">{token.fire_count}</span>
        </div>
        <div className="flex flex-col items-center space-y-1">
          <button
            onClick={() => handleReaction('poop')}
            className={`${getReactionButtonClass('poop')} hover:scale-110 transition-transform`}
            title="Trash"
          >
            🗑️
          </button>
          <span className="text-xs text-slate-400 font-medium">{token.poop_count}</span>
        </div>
        <div className="flex flex-col items-center space-y-1">
          <button
            onClick={() => handleReaction('up')}
            className={`${getReactionButtonClass('up')} hover:scale-110 transition-transform`}
            title="Bearish"
          >
            ⬆️
          </button>
          <span className="text-xs text-slate-400 font-medium">{token.up_count}</span>
        </div>
        <div className="flex flex-col items-center space-y-1">
          <button
            onClick={() => handleReaction('down')}
            className={`${getReactionButtonClass('down')} hover:scale-110 transition-transform`}
            title="Bullish"
          >
            ⬇️
          </button>
          <span className="text-xs text-slate-400 font-medium">{token.down_count}</span>
        </div>
      </div>
    </div>
  );
};

export default TokenCard;