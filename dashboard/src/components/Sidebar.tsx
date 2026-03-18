'use client';

import Link from 'next/link';
import { LayoutDashboard, Users, Radio, Settings, BarChart3, HelpCircle } from 'lucide-react';
import { usePathname } from 'next/navigation';
import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

const navItems = [
  { name: 'Dashboard', icon: LayoutDashboard, href: '/' },
  { name: 'Leads', icon: Users, href: '/leads' },
  { name: 'Signals', icon: Radio, href: '/signals' },
  { name: 'Reports', icon: BarChart3, href: '/reports' },
  { name: 'Settings', icon: Settings, href: '/settings' },
];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="w-64 glass h-screen fixed left-0 top-0 p-6 flex flex-col gap-8">
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-purple-600 rounded-xl flex items-center justify-center shadow-lg shadow-blue-500/20">
          <LayoutDashboard className="text-white w-6 h-6" />
        </div>
        <span className="text-xl font-bold text-white tracking-tight">ConnectFlow</span>
      </div>

      <nav className="flex-1 flex flex-col gap-1">
        {navItems.map((item) => (
          <Link
            key={item.name}
            href={item.href}
            className={cn(
              "flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200",
              pathname === item.href 
                ? "bg-blue-600/20 text-blue-400 border border-blue-500/30" 
                : "text-slate-400 hover:text-white hover:bg-slate-800/50"
            )}
          >
            <item.icon className="w-5 h-5" />
            <span className="font-medium">{item.name}</span>
          </Link>
        ))}
      </nav>

      <div className="mt-auto pt-6 border-t border-white/5">
        <Link 
          href="/support"
          className="flex items-center gap-3 px-4 py-3 rounded-xl text-slate-400 hover:text-white transition-all"
        >
          <HelpCircle className="w-5 h-5" />
          <span className="font-medium">Support</span>
        </Link>
      </div>
    </aside>
  );
}
