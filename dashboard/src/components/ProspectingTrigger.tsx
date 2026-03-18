'use client';

import { useState } from 'react';
import { Search, Loader2, Sparkles } from 'lucide-react';

export default function ProspectingTrigger() {
  const [keyword, setKeyword] = useState('');
  const [loading, setLoading] = useState(false);

  const handleStart = async () => {
    if (!keyword) return;
    setLoading(true);
    
    try {
      const res = await fetch(process.env.NEXT_PUBLIC_N8N_WEBHOOK_URL || '', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          keyword,
          secret: process.env.NEXT_PUBLIC_TRIGGER_SECRET 
        })
      });
      
      if (res.ok) {
        alert('Prospecting started! Leads will appear soon.');
        setKeyword('');
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="glass p-8 rounded-3xl mt-8 relative overflow-hidden group">
      <div className="absolute top-0 right-0 p-8 opacity-10 group-hover:opacity-20 transition-all">
        <Sparkles className="w-32 h-32 text-blue-500" />
      </div>

      <div className="relative z-10 max-w-2xl">
        <h2 className="text-2xl font-bold text-white mb-2">Find New Prospects</h2>
        <p className="text-slate-400 mb-6 font-medium">
          Enter a LinkedIn search URL or keywords to start the automated discovery loop.
        </p>

        <div className="flex gap-4">
          <div className="flex-1 relative">
            <Search className="w-5 h-5 text-slate-500 absolute left-4 top-1/2 -translate-y-1/2" />
            <input 
              type="text" 
              value={keyword}
              onChange={(e) => setKeyword(e.target.value)}
              placeholder="e.g. https://www.linkedin.com/search/results/people/..." 
              className="w-full bg-slate-900/50 border border-white/10 rounded-2xl pl-12 pr-4 py-4 text-white focus:outline-none focus:border-blue-500 transition-all font-medium"
            />
          </div>
          <button 
            onClick={handleStart}
            disabled={loading}
            className="px-8 py-4 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 text-white font-bold rounded-2xl shadow-lg shadow-blue-500/20 transition-all flex items-center gap-2 disabled:opacity-50"
          >
            {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : 'Launch Agent'}
          </button>
        </div>
      </div>
    </div>
  );
}
