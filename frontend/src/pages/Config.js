import React, { useEffect, useState } from 'react';
import axios from '../api/axios';
import { Settings, Plus, Save } from 'lucide-react';

const Config = () => {
  const [configs, setConfigs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingConfig, setEditingConfig] = useState(null);
  const [formData, setFormData] = useState({
    config_key: '',
    config_value: '',
    description: ''
  });

  useEffect(() => {
    fetchConfigs();
  }, []);

  const fetchConfigs = async () => {
    try {
      const response = await axios.get('/config');
      setConfigs(response.data);
    } catch (error) {
      console.error('Error:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingConfig) {
        await axios.patch(`/config/${editingConfig.config_key}`, {
          config_value: formData.config_value,
          description: formData.description
        });
        alert('Configuration updated');
      } else {
        await axios.post('/config', formData);
        alert('Configuration created');
      }
      setShowForm(false);
      setEditingConfig(null);
      setFormData({ config_key: '', config_value: '', description: '' });
      fetchConfigs();
    } catch (error) {
      alert('Failed: ' + (error.response?.data?.detail || error.message));
    }
  };

  const handleEdit = (config) => {
    setEditingConfig(config);
    setFormData({
      config_key: config.config_key,
      config_value: config.config_value || '',
      description: config.description || ''
    });
    setShowForm(true);
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Site Configuration</h1>
        <button onClick={() => setShowForm(true)} className="flex items-center space-x-2 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700">
          <Plus size={18} />
          <span>Add Config</span>
        </button>
      </div>

      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <div className="flex items-start space-x-3">
          <Settings className="text-blue-600 mt-1" size={20} />
          <div>
            <h3 className="font-semibold text-blue-900">Configuration Settings</h3>
            <p className="text-sm text-blue-800 mt-1">Manage site-wide configuration values. Common keys: contact_email, support_phone, paystack_public_key, site_maintenance, etc.</p>
          </div>
        </div>
      </div>

      <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          </div>
        ) : configs.length === 0 ? (
          <div className="p-12 text-center">
            <Settings className="mx-auto text-gray-400 mb-4" size={48} />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">No configurations yet</h3>
            <p className="text-gray-600 mb-4">Add your first site configuration to get started</p>
            <button onClick={() => setShowForm(true)} className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700">
              Add Configuration
            </button>
          </div>
        ) : (
          <div className="divide-y">
            {configs.map((config) => (
              <div key={config.id} className="p-6 hover:bg-gray-50">
                <div className="flex justify-between items-start">
                  <div className="flex-1">
                    <div className="flex items-center space-x-2 mb-2">
                      <code className="text-sm font-mono bg-gray-100 px-2 py-1 rounded text-blue-600">{config.config_key}</code>
                    </div>
                    <p className="text-gray-900 font-semibold mb-1">{config.config_value || '(empty)'}</p>
                    {config.description && (
                      <p className="text-sm text-gray-600">{config.description}</p>
                    )}
                    <p className="text-xs text-gray-500 mt-2">Last updated: {new Date(config.updated_at).toLocaleString()}</p>
                  </div>
                  <button onClick={() => handleEdit(config)} className="ml-4 text-blue-600 hover:text-blue-800 flex items-center space-x-1">
                    <Save size={16} />
                    <span className="text-sm">Edit</span>
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {showForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg shadow-xl max-w-lg w-full mx-4">
            <div className="p-6">
              <h2 className="text-2xl font-bold mb-4">{editingConfig ? 'Edit' : 'Add'} Configuration</h2>
              <form onSubmit={handleSubmit} className="space-y-4">
                <div>
                  <label className="block text-sm font-medium mb-1">Config Key</label>
                  <input
                    type="text"
                    required
                    value={formData.config_key}
                    onChange={(e) => setFormData({...formData, config_key: e.target.value})}
                    className="w-full border rounded-lg px-3 py-2 font-mono text-sm"
                    placeholder="e.g., contact_email"
                    disabled={editingConfig}
                  />
                  {!editingConfig && <p className="text-xs text-gray-500 mt-1">Use lowercase with underscores</p>}
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1">Config Value</label>
                  <input
                    type="text"
                    value={formData.config_value}
                    onChange={(e) => setFormData({...formData, config_value: e.target.value})}
                    className="w-full border rounded-lg px-3 py-2"
                    placeholder="Enter value"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1">Description</label>
                  <textarea
                    rows={3}
                    value={formData.description}
                    onChange={(e) => setFormData({...formData, description: e.target.value})}
                    className="w-full border rounded-lg px-3 py-2"
                    placeholder="What is this configuration for?"
                  />
                </div>
                <div className="flex space-x-3 pt-4">
                  <button type="submit" className="flex-1 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700">
                    {editingConfig ? 'Update' : 'Create'}
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setShowForm(false);
                      setEditingConfig(null);
                      setFormData({ config_key: '', config_value: '', description: '' });
                    }}
                    className="flex-1 bg-gray-200 text-gray-700 px-4 py-2 rounded-lg hover:bg-gray-300"
                  >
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

export default Config;