import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Trash2 } from 'lucide-react';
import { apiRequest } from '../api/client';
import { Layout } from '../components/Layout';
import { ResearchProject } from './DashboardPage';

export function MyResearchPage() {
  const [projects, setProjects] = useState<ResearchProject[]>([]);
  const [loading, setLoading] = useState(true);

  const load = () => {
    setLoading(true);
    apiRequest<ResearchProject[]>('/research')
      .then(setProjects)
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleDelete = async (id: number) => {
    if (!confirm('Delete this research project and all its sources/reports?')) return;
    await apiRequest(`/research/${id}`, { method: 'DELETE' });
    load();
  };

  return (
    <Layout>
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-slate-900">My Research History</h1>
        <Link to="/research/new" className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700">
          + New Research
        </Link>
      </div>

      <div className="mt-6 overflow-x-auto rounded-xl border border-slate-200 bg-white shadow-sm">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-200 bg-slate-50 text-xs uppercase text-slate-500">
            <tr>
              <th className="px-4 py-3">Title / Topic</th>
              <th className="px-4 py-3">Geography</th>
              <th className="px-4 py-3">Period</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3">Sources / Verified</th>
              <th className="px-4 py-3">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {loading ? (
              <tr><td colSpan={6} className="px-4 py-6 text-center text-slate-500">Loading...</td></tr>
            ) : projects.length === 0 ? (
              <tr><td colSpan={6} className="px-4 py-6 text-center text-slate-500">No research projects found.</td></tr>
            ) : (
              projects.map((p) => (
                <tr key={p.id} className="hover:bg-slate-50">
                  <td className="px-4 py-3 font-medium text-slate-900">
                    <Link to={`/research/${p.id}`} className="hover:text-blue-600">{p.title || p.research_topic}</Link>
                  </td>
                  <td className="px-4 py-3 text-slate-600">{p.geography}</td>
                  <td className="px-4 py-3 text-slate-600">{p.research_period}</td>
                  <td className="px-4 py-3">
                    <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-medium capitalize text-slate-700">
                      {p.status.replace('_', ' ')}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-slate-600">
                    {p.sources_count} sources / {p.verified_claims_count} verified
                  </td>
                  <td className="px-4 py-3 flex items-center gap-3">
                    <Link to={`/research/${p.id}`} className="text-blue-600 hover:underline font-medium">Open</Link>
                    <button onClick={() => handleDelete(p.id)} className="text-red-500 hover:text-red-700" title="Delete">
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </Layout>
  );
}
