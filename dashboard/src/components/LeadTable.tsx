'use client';

import { useEffect, useState } from 'react';
import { supabase } from '@/lib/supabase';
import { ExternalLink, MoreVertical, Search, Filter } from 'lucide-react';

export default function LeadTable() {
  const [leads, setLeads] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchLeads() {
      const { data, error } = await supabase
        .from('leads')
        .select('*')
        .order('created_at', { ascending: false })
        .limit(10);
      
      if (data) setLeads(data);
      setLoading(false);
    }
    fetchLeads();
  }, []);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'qualified': return 'text-purple-400 bg-purple-400/10 border-purple-400/20';
      case 'enriched': return 'text-blue-400 bg-blue-400/10 border-blue-400/20';
      case 'connection_sent': return 'text-emerald-400 bg-emerald-400/10 border-emerald-400/20';
      case 'replied': return 'text-cyan-400 bg-cyan-400/10 border-cyan-400/20';
      default: return 'text-slate-400 bg-slate-400/10 border-slate-400/20';
    }
  };

  return (
    <div className="glass rounded-2xl overflow-hidden mt-8">
      <div className="p-6 border-b border-white/5 flex items-center justify-between">
        <h3 className="text-lg font-bold text-white">Recent Prospects</h3>
        <div className="flex gap-4">
          <div className="relative">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input 
              type="text" 
              placeholder="Search leads..." 
              className="bg-slate-800/50 border border-white/10 rounded-xl pl-10 pr-4 py-2 text-sm text-white focus:outline-none focus:border-blue-500 transition-all"
            />
          </div>
          <button className="p-2 bg-slate-800/50 border border-white/10 rounded-xl text-slate-400 hover:text-white transition-all">
            <Filter className="w-4 h-4" />
          </button>
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left">
          <thead className="bg-slate-800/30 text-slate-400 text-xs uppercase tracking-wider">
            <tr>
              <th className="px-6 py-4 font-semibold">Name / Role</th>
              <th className="px-6 py-4 font-semibold">Company</th>
              <th className="px-6 py-4 font-semibold">Status</th>
              <th className="px-6 py-4 font-semibold">Tier</th>
              <th className="px-6 py-4 font-semibold text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-white/5">
            {loading ? (
              <tr><td colSpan={5} className="px-6 py-12 text-center text-slate-400">Loading leads...</td></tr>
            ) : leads.map((lead) => (
              <tr key={lead.id} className="hover:bg-white/5 transition-all group">
                <td className="px-6 py-4">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-lg bg-slate-800 flex items-center justify-center text-blue-400 font-bold border border-white/5">
                      {lead.full_name?.charAt(0)}
                    </div>
                    <div>
                      <div className="text-sm font-bold text-white">{lead.full_name}</div>
                      <div className="text-xs text-slate-500 font-medium truncate max-w-[200px]">{lead.headline}</div>
                    </div>
                  </div>
                </td>
                <td className="px-6 py-4 text-sm text-slate-300 font-medium">
                  {lead.company_name}
                </td>
                <td className="px-6 py-4">
                  <span className={`px-3 py-1 rounded-full text-xs font-bold border ${getStatusColor(lead.status)}`}>
                    {lead.status?.replace('_', ' ')}
                  </span>
                </td>
                <td className="px-6 py-4 text-sm font-medium text-slate-300 uppercase">
                  {lead.lead_tier?.split('_')[1] || 'TBD'}
                </td>
                <td className="px-6 py-4 text-right">
                  <div className="flex items-center justify-end gap-2 opacity-0 group-hover:opacity-100 transition-all">
                    <a href={lead.linkedin_profile} target="_blank" className="p-2 hover:text-blue-400 transition-all">
                      <ExternalLink className="w-4 h-4" />
                    </a>
                    <button className="p-2 hover:text-white transition-all">
                      <MoreVertical className="w-4 h-4" />
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
