import Stats from "@/components/Stats";
import LeadTable from "@/components/LeadTable";
import ProspectingTrigger from "@/components/ProspectingTrigger";
import { Bell, Search } from "lucide-react";

export default function Home() {
  return (
    <div className="max-w-7xl mx-auto">
      {/* Header */}
      <header className="flex items-center justify-between mb-12">
        <div>
          <h1 className="text-3xl font-bold text-white mb-2">Outbound Dashboard</h1>
          <p className="text-slate-400 font-medium">Monitoring your LinkedIn automation and deal signals.</p>
        </div>
        
        <div className="flex items-center gap-4">
          <div className="relative group">
            <Search className="w-5 h-5 text-slate-500 absolute left-4 top-1/2 -translate-y-1/2 group-focus-within:text-blue-400 transition-all" />
            <input 
              type="text" 
              placeholder="Quick search..." 
              className="bg-slate-900/50 border border-white/10 rounded-2xl pl-12 pr-4 py-3 text-sm text-white focus:outline-none focus:border-blue-500 transition-all w-64"
            />
          </div>
          <button className="p-3 glass rounded-2xl relative hover:bg-slate-800 transition-all">
            <Bell className="w-5 h-5 text-slate-400" />
            <span className="absolute top-3 right-3 w-2 h-2 bg-blue-500 rounded-full border-2 border-slate-900"></span>
          </button>
          <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-indigo-500 to-purple-600 p-[1px]">
            <div className="w-full h-full rounded-2xl bg-slate-900 flex items-center justify-center overflow-hidden">
              <img 
                src="https://api.dicebear.com/7.x/avataaars/svg?seed=Alex" 
                alt="User" 
                className="w-8 h-8"
              />
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <Stats />
      
      <div className="grid grid-cols-1 gap-8 mt-12">
        <ProspectingTrigger />
        <LeadTable />
      </div>

      {/* Footer / Status */}
      <footer className="mt-16 pt-8 border-t border-white/5 flex items-center justify-between text-slate-500 text-sm font-medium">
        <div className="flex items-center gap-6">
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 bg-emerald-500 rounded-full animate-pulse"></div>
            FastAPI logic: v3.1 Online
          </div>
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 bg-emerald-500 rounded-full animate-pulse"></div>
            N8N Orchestrator: Active
          </div>
        </div>
        <div>
          © 2026 ConnectFlow AI
        </div>
      </footer>
    </div>
  );
}
