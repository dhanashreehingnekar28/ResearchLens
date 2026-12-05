import { useEffect, useState } from 'react';
import { apiRequest } from '../api/client';
import { Layout } from '../components/Layout';
import { User } from '../context/AuthContext';

export function AdminDashboardPage() {
  const [stats, setStats] = useState<any>(null);
  const [users, setUsers] = useState<User[]>([]);
  const [projects, setProjects] = useState<any[]>([]);
  const [activity, setActivity] = useState<any[]>([]);

  const load = async () => {
    const [s, u, p, a] = await Promise.all([
      apiRequest('/admin/dashboard'),
      apiRequest<User[]>('/admin/users'),
      apiRequest<any[]>('/admin/research'),
      apiRequest<any[]>('/admin/activity'),
    ]);
    setStats(s);
    setUsers(u);
    setProjects(p);
    setActivity(a);
  };

  useEffect(() => {
    load();
  }, []);

  const toggleStatus = async (u: User) => {
    const next = u.account_status === 'active' ? 'deactivated' : 'active';
    await apiRequest(`/admin/users/${u.id}/status`, {
      method: 'PATCH',
      body: JSON.stringify({ account_status: next }),
    });
    load();
  };

  return (
    <Layout>
      <h1 className="text-2xl font-bold text-slate-900">Administrator Dashboard</h1>
      <p className="text-sm text-slate-500">Platform-wide monitoring, user management, and workflow health.</p>

      {stats && (
        <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <Metric label="Total Users" value={stats.total_users} />
          <Metric label="Active Users" value={stats.active_users} />
          <Metric label="Total Projects" value={stats.total_projects} />
          <Metric label="Completed / Failed" value={`${stats.completed_projects} / ${stats.failed_projects}`} />
        </div>
      )}

      <div className="mt-8 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-lg font-semibold text-slate-900">Registered Users</h2>
        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b text-xs uppercase text-slate-500">
              <tr>
                <th className="py-2">Name</th>
                <th className="py-2">Email</th>
                <th className="py-2">Role</th>
                <th className="py-2">Status</th>
                <th className="py-2">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {users.map((u) => (
                <tr key={u.id}>
                  <td className="py-2.5 font-medium">{u.name}</td>
                  <td className="py-2.5 text-slate-600">{u.email}</td>
                  <td className="py-2.5 uppercase text-xs font-semibold">{u.role}</td>
                  <td className="py-2.5">{u.account_status}</td>
                  <td className="py-2.5">
                    {u.role !== 'admin' && (
                      <button
                        onClick={() => toggleStatus(u)}
                        className="text-xs font-semibold text-blue-600 hover:underline"
                      >
                        {u.account_status === 'active' ? 'Deactivate' : 'Activate'}
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="mt-8 grid gap-6 lg:grid-cols-2">
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="text-lg font-semibold text-slate-900">All Research Projects</h2>
          <div className="mt-4 space-y-2 text-xs">
            {projects.map((p) => (
              <div key={p.id} className="flex justify-between border-b border-slate-100 pb-2">
                <div>
                  <p className="font-semibold text-slate-800">{p.title || p.research_topic}</p>
                  <p className="text-slate-500">{p.owner_email}</p>
                </div>
                <span className="font-medium capitalize text-slate-700">{p.status}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="text-lg font-semibold text-slate-900">Recent Audit Activity</h2>
          <div className="mt-4 space-y-2 text-xs">
            {activity.map((a) => (
              <div key={a.id} className="border-b border-slate-100 pb-2">
                <span className="font-semibold text-slate-800">{a.action}</span>
                <p className="text-slate-500">{a.details}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </Layout>
  );
}

function Metric({ label, value }: { label: string; value: any }) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <span className="text-xs font-medium text-slate-500">{label}</span>
      <p className="mt-1 text-2xl font-bold text-slate-900">{value}</p>
    </div>
  );
}
