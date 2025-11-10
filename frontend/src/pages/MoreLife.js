import React, { useEffect, useState } from 'react';
import axios from '../api/axios';
import { Search, Download, Eye, Filter } from 'lucide-react';

const MoreLife = () => {
  const [sessions, setSessions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [selectedSession, setSelectedSession] = useState(null);

  useEffect(() => {
    fetchSessions();
  }, [search, statusFilter]);

  const fetchSessions = async () => {
    try {
      const params = {};
      if (search) params.search = search;
      if (statusFilter) params.status_filter = statusFilter;
      
      const response = await axios.get('/morelife', { params });
      setSessions(response.data);
    } catch (error) {
      console.error('Error:', error);
    } finally {
      setLoading(false);
    }
  };

  const updateStatus = async (id, field, value) => {
    try {
      await axios.patch(`/morelife/${id}`, { [field]: value });
      fetchSessions();
      alert('Status updated successfully');
    } catch (error) {
      alert('Failed to update status');
    }
  };

  const exportToCSV = async () => {
    try {
      const response = await axios.get('/morelife/export/csv', { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', 'morelife_sessions.csv');
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (error) {
      alert('Failed to export data');
    }
  };

  const viewDetails = async (id) => {
    try {
      const response = await axios.get(`/morelife/${id}`);
      setSelectedSession(response.data);
    } catch (error) {
      alert('Failed to load details');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">MoreLife Sessions</h1>
        <button onClick={exportToCSV} className="flex items-center space-x-2 bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700">
          <Download size={18} />
          <span>Export CSV</span>
        </button>
      </div>

      <div className="bg-white rounded-lg shadow-sm p-4 border">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" size={20} />
            <input
              type="text"
              placeholder="Search..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-10 pr-4 py-2 border rounded-lg"
            />
          </div>
          <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)} className="px-4 py-2 border rounded-lg">
            <option value="">All Statuses</option>
            <option value="pending">Pending</option>
            <option value="confirmed">Confirmed</option>
            <option value="completed">Completed</option>
          </select>
          <div className="text-sm text-gray-600 flex items-center">
            <Filter size={16} className="mr-2" />
            {sessions.length} sessions found
          </div>
        </div>
      </div>

      <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-50 border-b">
                <tr>
                  <th className="text-left py-3 px-4 text-sm font-semibold">Reference</th>
                  <th className="text-left py-3 px-4 text-sm font-semibold">Name</th>
                  <th className="text-left py-3 px-4 text-sm font-semibold">Email</th>
                  <th className="text-left py-3 px-4 text-sm font-semibold">Session Type</th>
                  <th className="text-left py-3 px-4 text-sm font-semibold">Price</th>
                  <th className="text-left py-3 px-4 text-sm font-semibold">Payment</th>
                  <th className="text-left py-3 px-4 text-sm font-semibold">Status</th>
                  <th className="text-left py-3 px-4 text-sm font-semibold">Actions</th>
                </tr>
              </thead>
              <tbody>
                {sessions.map((session) => (
                  <tr key={session.id} className="border-b hover:bg-gray-50">
                    <td className="py-3 px-4 text-sm font-mono">{session.reference}</td>
                    <td className="py-3 px-4 text-sm">{session.full_name}</td>
                    <td className="py-3 px-4 text-sm">{session.email}</td>
                    <td className="py-3 px-4 text-sm">{session.session_type}</td>
                    <td className="py-3 px-4 text-sm font-semibold">₦{parseFloat(session.session_price).toLocaleString()}</td>
                    <td className="py-3 px-4">
                      <select
                        value={session.payment_status}
                        onChange={(e) => updateStatus(session.id, 'payment_status', e.target.value)}
                        className={`px-2 py-1 text-xs rounded-full ${
                          session.payment_status === 'paid' ? 'bg-green-100 text-green-700' :
                          session.payment_status === 'failed' ? 'bg-red-100 text-red-700' :
                          'bg-yellow-100 text-yellow-700'
                        }`}
                      >
                        <option value="pending">Pending</option>
                        <option value="paid">Paid</option>
                        <option value="failed">Failed</option>
                      </select>
                    </td>
                    <td className="py-3 px-4">
                      <select
                        value={session.status}
                        onChange={(e) => updateStatus(session.id, 'status', e.target.value)}
                        className={`px-2 py-1 text-xs rounded-full ${
                          session.status === 'completed' ? 'bg-green-100 text-green-700' :
                          session.status === 'confirmed' ? 'bg-blue-100 text-blue-700' :
                          'bg-yellow-100 text-yellow-700'
                        }`}
                      >
                        <option value="pending">Pending</option>
                        <option value="confirmed">Confirmed</option>
                        <option value="completed">Completed</option>
                      </select>
                    </td>
                    <td className="py-3 px-4">
                      <button onClick={() => viewDetails(session.id)} className="text-blue-600 hover:text-blue-800">
                        <Eye size={18} />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {selectedSession && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg shadow-xl max-w-3xl w-full mx-4 max-h-[90vh] overflow-y-auto">
            <div className="p-6">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-2xl font-bold">Session Details</h2>
                <button onClick={() => setSelectedSession(null)} className="text-gray-400 hover:text-gray-600 text-2xl">×</button>
              </div>
              <div className="space-y-3">
                <div className="grid grid-cols-2 gap-4">
                  <div><p className="text-sm text-gray-600">Reference</p><p className="font-semibold">{selectedSession.reference}</p></div>
                  <div><p className="text-sm text-gray-600">Full Name</p><p className="font-semibold">{selectedSession.full_name}</p></div>
                  <div><p className="text-sm text-gray-600">Email</p><p className="font-semibold">{selectedSession.email}</p></div>
                  <div><p className="text-sm text-gray-600">Phone</p><p className="font-semibold">{selectedSession.phone}</p></div>
                  <div><p className="text-sm text-gray-600">Location</p><p className="font-semibold">{selectedSession.location}</p></div>
                  <div><p className="text-sm text-gray-600">Age</p><p className="font-semibold">{selectedSession.age}</p></div>
                  <div><p className="text-sm text-gray-600">Education</p><p className="font-semibold">{selectedSession.education_level}</p></div>
                  <div><p className="text-sm text-gray-600">Session Type</p><p className="font-semibold">{selectedSession.session_type}</p></div>
                  <div><p className="text-sm text-gray-600">Price</p><p className="font-semibold">₦{parseFloat(selectedSession.session_price).toLocaleString()}</p></div>
                  <div><p className="text-sm text-gray-600">Start Month</p><p className="font-semibold">{selectedSession.start_month}</p></div>
                  <div><p className="text-sm text-gray-600">Medication</p><p className="font-semibold">{selectedSession.on_medication}</p></div>
                  <div><p className="text-sm text-gray-600">Duration</p><p className="font-semibold">{selectedSession.challenge_duration}</p></div>
                </div>
                <div className="col-span-2">
                  <p className="text-sm text-gray-600">Challenges</p>
                  <p className="font-semibold">{JSON.parse(selectedSession.challenges || '[]').join(', ')}</p>
                </div>
                <div className="col-span-2">
                  <p className="text-sm text-gray-600">Challenge Cause</p>
                  <p className="font-semibold">{selectedSession.challenge_cause}</p>
                </div>
                {selectedSession.trigger_incident && (
                  <div className="col-span-2">
                    <p className="text-sm text-gray-600">Trigger Incident</p>
                    <p className="font-semibold">{selectedSession.trigger_incident}</p>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default MoreLife;