import LeadTable from "@/components/LeadTable";

export default function LeadsPage() {
  return (
    <div className="max-w-7xl mx-auto">
      <header className="mb-8">
        <h1 className="text-3xl font-bold text-white mb-2">Lead Management</h1>
        <p className="text-slate-400 font-medium">View and manage all prospects in your outreach pipeline.</p>
      </header>

      <LeadTable />
    </div>
  );
}
