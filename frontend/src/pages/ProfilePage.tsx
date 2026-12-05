import { useState } from 'react';
import { apiRequest } from '../api/client';
import { Layout } from '../components/Layout';
import { useAuth } from '../context/AuthContext';

export function ProfilePage() {
  const { user, refreshUser } = useAuth();
  const [name, setName] = useState(user?.name || '');
  const [msg, setMsg] = useState('');
  const [error, setError] = useState('');

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg('');
    setError('');
    try {
      await apiRequest('/auth/profile', {
        method: 'PUT',
        body: JSON.stringify({ name }),
      });
      await refreshUser();
      setMsg('Profile updated successfully.');
    } catch (err: any) {
      setError(err.message);
    }
  };

  return (
    <Layout>
      <div className="mx-auto max-w-xl">
        <h1 className="text-2xl font-bold text-slate-900">Profile & Account Settings</h1>
        <form onSubmit={handleSave} className="mt-6 space-y-4 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          {msg && <div className="rounded-lg bg-emerald-50 p-3 text-sm text-emerald-700">{msg}</div>}
          {error && <div className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</div>}
          <div>
            <label className="block text-sm font-medium text-slate-700">Full Name</label>
            <input
              type="text"
              required
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700">Email</label>
            <input
              type="text"
              disabled
              value={user?.email || ''}
              className="mt-1 w-full rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-sm text-slate-500"
            />
          </div>
          <div className="flex gap-4 text-xs text-slate-600">
            <span>Role: <strong className="uppercase">{user?.role}</strong></span>
            <span>Email Verified: <strong>{user?.email_verified ? 'Yes' : 'No'}</strong></span>
          </div>
          <button type="submit" className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700">
            Save Changes
          </button>
        </form>
      </div>
    </Layout>
  );
}
