'use client';

import { Users, CheckCircle2, MessageSquare, Target } from 'lucide-react';

interface Stat {
  name: string;
  value: string;
  change: string;
  icon: any;
  color: string;
}

const stats: Stat[] = [
  { name: 'Total Leads', value: '1,284', change: '+12%', icon: Users, color: 'text-blue-400' },
  { name: 'Qualified', value: '452', change: '+5%', icon: Target, color: 'text-purple-400' },
  { name: 'Connected', value: '182', change: '+18%', icon: CheckCircle2, color: 'text-emerald-400' },
  { name: 'Replies', value: '43', change: '+2%', icon: MessageSquare, color: 'text-cyan-400' },
];

export default function Stats() {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      {stats.map((stat) => (
        <div key={stat.name} className="glass p-6 rounded-2xl glass-hover">
          <div className="flex items-center justify-between mb-4">
            <div className={`p-3 rounded-xl bg-slate-800/50 ${stat.color}`}>
              <stat.icon className="w-6 h-6" />
            </div>
            <span className="text-emerald-400 text-sm font-medium bg-emerald-400/10 px-2 py-1 rounded-lg">
              {stat.change}
            </span>
          </div>
          <div>
            <p className="text-slate-400 text-sm font-medium mb-1">{stat.name}</p>
            <p className="text-2xl font-bold text-white">{stat.value}</p>
          </div>
        </div>
      ))}
    </div>
  );
}
