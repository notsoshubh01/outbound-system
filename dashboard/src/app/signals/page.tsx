'use client';

import { useEffect, useState } from 'react';
import { supabase } from '@/lib/supabase';
import { Radio, Zap, UserPlus, MessageCircle } from 'lucide-react';

export default function SignalsPage() {
  const [signals, setSignals] = useState<any[]>([]);

  useEffect(() => {
    async function fetchSignals() {
      const { data } = await supabase
        .from('action_logs')
        .select('*, leads(full_name)')
        .order('created_at', { ascending: false })
        .limit(20);
      
      if (data) setSignals(data);
    }
    fetchSignals();
  }, []);

  const getIcon = (action: string) => {
    switch (action) {
      case 'connection_sent': return UserPlus;
      case 'enriched': return Zap;
      case 'reply_received': return MessageCircle;
      default: return Radio;
    }
  };

  return (
    <div className="max-w-4xl mx-auto">
      <header className="mb-12">
        <h1 className="text-3xl font-bold text-white mb-2">Signal Intelligence</h1>
        <p className="text-slate-400 font-medium">Real-time log of agent activities and prospect interactions.</p>
      </header>

      <div className="space-y-4">
        {signals.map((signal) => {
          const Icon = getIcon(signal.action_type);
          return (
            <div key={signal.id} className="glass p-6 rounded-2xl flex items-start gap-4 glass-hover">
              <div className="p-3 rounded-xl bg-slate-800 text-blue-400">
                <Icon className="w-5 h-5" />
              </div>
              <div className="flex-1">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-white font-bold">{signal.leads?.full_name || 'System Agent'}</span>
                  <span className="text-slate-500 text-xs font-medium">
                    {new Date(signal.created_at).toLocaleTimeString()}
                  </span>
                </div>
                <p className="text-slate-400 text-sm font-medium">
                  {signal.action_type.replace('_', ' ')}: {JSON.stringify(signal.metadata).substring(0, 100)}...
                </p>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
