import React, { useEffect, useState } from 'react';
import axios from '../api/axios';
import { Plus, Edit, Trash2, Calendar } from 'lucide-react';

const Conferences2026 = () => {
  const [conferences, setConferences] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editing, setEditing] = useState(null);
  const [formData, setFormData] = useState({
    title: '',
    date_start: '',
    date_end: '',
    price: '',
    description: '',
    target_audience: '',
    icon: 'fas fa-users',
    is_active: 1
  });

  useEffect(() => {
    fetchConferences();
  }, []);

  const fetchConferences = async () => {
    try {
      const response = await axios.get('/conferences-2026');
      setConferences(response.data);
    } catch (error) {
      console.error('Error:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const dataToSend = {...formData};
      if (dataToSend.price === '') {
        dataToSend.price = null;
      }
      
      if (editing) {
        await axios.patch(`/conferences-2026/${editing.id}`, dataToSend);
        alert('Conference updated');
      } else {
        await axios.post('/conferences-2026', dataToSend);
        alert('Conference added');
      }
      setShowForm(false);
      setEditing(null);
      resetForm();
      fetchConferences();
    } catch (error) {
      alert('Failed: ' + (error.response?.data?.detail || error.message));
    }
  };

  const handleEdit = (conference) => {
    setEditing(conference);
    setFormData({
      title: conference.title,
      date_start: conference.date_start,
      date_end: conference.date_end,
      price: conference.price || '',
      description: conference.description || '',
      target_audience: conference.target_audience || '',
      icon: conference.icon,
      is_active: conference.is_active
    });
    setShowForm(true);
  };

  const handleDelete = async (id) => {
    if (window.confirm('Delete this conference?')) {
      try {
        await axios.delete(`/conferences-2026/${id}`);
        alert('Deleted');
        fetchConferences();
      } catch (error) {
        alert('Failed to delete');
      }
    }
  };

  const resetForm = () => {
    setFormData({ title: '', date_start: '', date_end: '', price: '', description: '', target_audience: '', icon: 'fas fa-users', is_active: 1 });
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">2026 Conferences</h1>
        <button onClick={() => setShowForm(true)} className="flex items-center space-x-2 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700">
          <Plus size={18} />
          <span>Add Conference</span>
        </button>
      </div>

      <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 p-6">
            {conferences.map((conf) => (
              <div key={conf.id} className="border rounded-lg p-6 hover:shadow-lg transition-shadow">
                <div className="flex items-start justify-between mb-4">
                  <div className="flex items-center space-x-3">
                    <div className="bg-blue-100 p-3 rounded-lg">
                      <i className={`${conf.icon} text-blue-600 text-2xl`}></i>
                    </div>
                    <div>
                      <h3 className="text-xl font-bold text-gray-900">{conf.title}</h3>
                      <p className="text-sm text-gray-600">
                        <Calendar className="inline" size={14} /> {conf.date_start} - {conf.date_end}
                      </p>
                    </div>
                  </div>
                  <span className={`px-2 py-1 text-xs rounded-full ${conf.is_active ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`}>
                    {conf.is_active ? 'Active' : 'Inactive'}
                  </span>
                </div>
                {conf.price && (
                  <div className="text-2xl font-bold text-blue-600 mb-3">
                    ₦{parseFloat(conf.price).toLocaleString()}
                  </div>
                )}
                {conf.description && <p className="text-gray-700 mb-3">{conf.description}</p>}
                {conf.target_audience && (
                  <div className="bg-gray-50 p-3 rounded-lg mb-4">
                    <p className="text-sm text-gray-700"><strong>Target:</strong> {conf.target_audience}</p>
                  </div>
                )}
                <div className="flex justify-end space-x-2">
                  <button onClick={() => handleEdit(conf)} className="text-blue-600 hover:text-blue-800">
                    <Edit size={18} />
                  </button>
                  <button onClick={() => handleDelete(conf.id)} className="text-red-600 hover:text-red-800">
                    <Trash2 size={18} />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {showForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg shadow-xl max-w-3xl w-full mx-4 max-h-[90vh] overflow-y-auto">
            <div className="p-6">
              <h2 className="text-2xl font-bold mb-4">{editing ? 'Edit' : 'Add'} Conference</h2>
              <form onSubmit={handleSubmit} className="space-y-4">
                <div>
                  <label className="block text-sm font-medium mb-1">Title</label>
                  <input type="text" required value={formData.title} onChange={(e) => setFormData({...formData, title: e.target.value})} className="w-full border rounded-lg px-3 py-2" />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium mb-1">Start Date</label>
                    <input type="text" required value={formData.date_start} onChange={(e) => setFormData({...formData, date_start: e.target.value})} className="w-full border rounded-lg px-3 py-2" placeholder="e.g., January 15, 2026" />
                  </div>
                  <div>
                    <label className="block text-sm font-medium mb-1">End Date</label>
                    <input type="text" required value={formData.date_end} onChange={(e) => setFormData({...formData, date_end: e.target.value})} className="w-full border rounded-lg px-3 py-2" placeholder="e.g., January 16, 2026" />
                  </div>
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1">Price (₦)</label>
                  <input type="number" value={formData.price} onChange={(e) => setFormData({...formData, price: e.target.value})} className="w-full border rounded-lg px-3 py-2" placeholder="Leave empty if TBD" />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1">Description</label>
                  <textarea rows={3} value={formData.description} onChange={(e) => setFormData({...formData, description: e.target.value})} className="w-full border rounded-lg px-3 py-2" />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1">Target Audience</label>
                  <textarea rows={2} value={formData.target_audience} onChange={(e) => setFormData({...formData, target_audience: e.target.value})} className="w-full border rounded-lg px-3 py-2" />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium mb-1">Icon Class</label>
                    <input type="text" value={formData.icon} onChange={(e) => setFormData({...formData, icon: e.target.value})} className="w-full border rounded-lg px-3 py-2" placeholder="fas fa-users" />
                  </div>
                  <div>
                    <label className="flex items-center space-x-2 mt-7">
                      <input type="checkbox" checked={formData.is_active === 1} onChange={(e) => setFormData({...formData, is_active: e.target.checked ? 1 : 0})} />
                      <span className="text-sm font-medium">Active</span>
                    </label>
                  </div>
                </div>
                <div className="flex space-x-3 pt-4">
                  <button type="submit" className="flex-1 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700">
                    {editing ? 'Update' : 'Add'}
                  </button>
                  <button type="button" onClick={() => { setShowForm(false); setEditing(null); resetForm(); }} className="flex-1 bg-gray-200 text-gray-700 px-4 py-2 rounded-lg hover:bg-gray-300">
                    Cancel
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Conferences2026;