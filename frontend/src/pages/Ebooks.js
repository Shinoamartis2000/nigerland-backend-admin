import React, { useEffect, useState } from 'react';
import axios from '../api/axios';
import { Plus, Edit, Trash2, Download, BookOpen } from 'lucide-react';

const Ebooks = () => {
  const [activeTab, setActiveTab] = useState('catalog');
  const [catalog, setCatalog] = useState([]);
  const [purchases, setPurchases] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingEbook, setEditingEbook] = useState(null);
  const [formData, setFormData] = useState({
    ebook_id: '',
    title: '',
    description: '',
    author: '',
    price: '',
    cover_image_url: '',
    file_url: '',
    is_available: 1
  });

  useEffect(() => {
    fetchData();
  }, [activeTab]);

  const fetchData = async () => {
    setLoading(true);
    try {
      if (activeTab === 'catalog') {
        const response = await axios.get('/ebooks/catalog');
        setCatalog(response.data);
      } else {
        const response = await axios.get('/ebooks/purchases');
        setPurchases(response.data);
      }
    } catch (error) {
      console.error('Error:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingEbook) {
        await axios.patch(`/ebooks/catalog/${editingEbook.id}`, formData);
        alert('Ebook updated successfully');
      } else {
        await axios.post('/ebooks/catalog', formData);
        alert('Ebook added successfully');
      }
      setShowForm(false);
      setEditingEbook(null);
      resetForm();
      fetchData();
    } catch (error) {
      alert('Failed: ' + (error.response?.data?.detail || error.message));
    }
  };

  const handleEdit = (ebook) => {
    setEditingEbook(ebook);
    setFormData({
      ebook_id: ebook.ebook_id,
      title: ebook.title,
      description: ebook.description || '',
      author: ebook.author || '',
      price: ebook.price,
      cover_image_url: ebook.cover_image_url || '',
      file_url: ebook.file_url || '',
      is_available: ebook.is_available
    });
    setShowForm(true);
  };

  const handleDelete = async (id) => {
    if (window.confirm('Are you sure you want to delete this ebook?')) {
      try {
        await axios.delete(`/ebooks/catalog/${id}`);
        alert('Ebook deleted');
        fetchData();
      } catch (error) {
        alert('Failed to delete');
      }
    }
  };

  const resetForm = () => {
    setFormData({
      ebook_id: '',
      title: '',
      description: '',
      author: '',
      price: '',
      cover_image_url: '',
      file_url: '',
      is_available: 1
    });
  };

  const exportPurchases = async () => {
    try {
      const response = await axios.get('/ebooks/purchases/export/csv', { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', 'ebook_purchases.csv');
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (error) {
      alert('Export failed');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Ebook Management</h1>
        {activeTab === 'catalog' ? (
          <button onClick={() => setShowForm(true)} className="flex items-center space-x-2 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700">
            <Plus size={18} />
            <span>Add Ebook</span>
          </button>
        ) : (
          <button onClick={exportPurchases} className="flex items-center space-x-2 bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700">
            <Download size={18} />
            <span>Export CSV</span>
          </button>
        )}
      </div>

      <div className="bg-white rounded-lg shadow-sm border">
        <div className="flex border-b">
          <button
            onClick={() => setActiveTab('catalog')}
            className={`flex-1 py-3 px-4 font-semibold ${activeTab === 'catalog' ? 'border-b-2 border-blue-600 text-blue-600' : 'text-gray-600'}`}
          >
            Ebook Catalog
          </button>
          <button
            onClick={() => setActiveTab('purchases')}
            className={`flex-1 py-3 px-4 font-semibold ${activeTab === 'purchases' ? 'border-b-2 border-blue-600 text-blue-600' : 'text-gray-600'}`}
          >
            Purchases
          </button>
        </div>
      </div>

      {loading ? (
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
        </div>
      ) : activeTab === 'catalog' ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {catalog.map((ebook) => (
            <div key={ebook.id} className="bg-white rounded-lg shadow-sm border p-4 hover:shadow-md transition-shadow">
              {ebook.cover_image_url && (
                <img src={ebook.cover_image_url} alt={ebook.title} className="w-full h-48 object-cover rounded-lg mb-3" />
              )}
              <h3 className="text-lg font-bold text-gray-900 mb-2">{ebook.title}</h3>
              <p className="text-sm text-gray-600 mb-2">{ebook.author}</p>
              <p className="text-xl font-bold text-blue-600 mb-3">₦{parseFloat(ebook.price).toLocaleString()}</p>
              <p className="text-sm text-gray-700 mb-3 line-clamp-2">{ebook.description}</p>
              <div className="flex items-center justify-between">
                <span className={`px-2 py-1 text-xs rounded-full ${ebook.is_available ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`}>
                  {ebook.is_available ? 'Available' : 'Unavailable'}
                </span>
                <div className="flex space-x-2">
                  <button onClick={() => handleEdit(ebook)} className="text-blue-600 hover:text-blue-800">
                    <Edit size={18} />
                  </button>
                  <button onClick={() => handleDelete(ebook.id)} className="text-red-600 hover:text-red-800">
                    <Trash2 size={18} />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-50 border-b">
                <tr>
                  <th className="text-left py-3 px-4 text-sm font-semibold">Reference</th>
                  <th className="text-left py-3 px-4 text-sm font-semibold">Customer</th>
                  <th className="text-left py-3 px-4 text-sm font-semibold">Email</th>
                  <th className="text-left py-3 px-4 text-sm font-semibold">Ebook</th>
                  <th className="text-left py-3 px-4 text-sm font-semibold">Amount</th>
                  <th className="text-left py-3 px-4 text-sm font-semibold">Status</th>
                  <th className="text-left py-3 px-4 text-sm font-semibold">Date</th>
                </tr>
              </thead>
              <tbody>
                {purchases.map((purchase) => (
                  <tr key={purchase.id} className="border-b hover:bg-gray-50">
                    <td className="py-3 px-4 text-sm font-mono">{purchase.reference}</td>
                    <td className="py-3 px-4 text-sm">{purchase.full_name}</td>
                    <td className="py-3 px-4 text-sm">{purchase.email}</td>
                    <td className="py-3 px-4 text-sm">{purchase.ebook_title}</td>
                    <td className="py-3 px-4 text-sm font-semibold">₦{parseFloat(purchase.amount).toLocaleString()}</td>
                    <td className="py-3 px-4">
                      <span className={`px-2 py-1 text-xs rounded-full ${
                        purchase.status === 'paid' ? 'bg-green-100 text-green-700' :
                        purchase.status === 'failed' ? 'bg-red-100 text-red-700' :
                        'bg-yellow-100 text-yellow-700'
                      }`}>
                        {purchase.status}
                      </span>
                    </td>
                    <td className="py-3 px-4 text-sm text-gray-600">{new Date(purchase.created_at).toLocaleDateString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {showForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full mx-4 max-h-[90vh] overflow-y-auto">
            <div className="p-6">
              <h2 className="text-2xl font-bold mb-4">{editingEbook ? 'Edit Ebook' : 'Add New Ebook'}</h2>
              <form onSubmit={handleSubmit} className="space-y-4">
                <div>
                  <label className="block text-sm font-medium mb-1">Ebook ID</label>
                  <input type="text" required value={formData.ebook_id} onChange={(e) => setFormData({...formData, ebook_id: e.target.value})} className="w-full border rounded-lg px-3 py-2" disabled={editingEbook} />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1">Title</label>
                  <input type="text" required value={formData.title} onChange={(e) => setFormData({...formData, title: e.target.value})} className="w-full border rounded-lg px-3 py-2" />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1">Author</label>
                  <input type="text" value={formData.author} onChange={(e) => setFormData({...formData, author: e.target.value})} className="w-full border rounded-lg px-3 py-2" />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1">Price (₦)</label>
                  <input type="number" required value={formData.price} onChange={(e) => setFormData({...formData, price: e.target.value})} className="w-full border rounded-lg px-3 py-2" />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1">Description</label>
                  <textarea rows={3} value={formData.description} onChange={(e) => setFormData({...formData, description: e.target.value})} className="w-full border rounded-lg px-3 py-2" />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1">Cover Image URL</label>
                  <input type="url" value={formData.cover_image_url} onChange={(e) => setFormData({...formData, cover_image_url: e.target.value})} className="w-full border rounded-lg px-3 py-2" />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1">File URL</label>
                  <input type="url" value={formData.file_url} onChange={(e) => setFormData({...formData, file_url: e.target.value})} className="w-full border rounded-lg px-3 py-2" />
                </div>
                <div>
                  <label className="flex items-center space-x-2">
                    <input type="checkbox" checked={formData.is_available === 1} onChange={(e) => setFormData({...formData, is_available: e.target.checked ? 1 : 0})} />
                    <span className="text-sm font-medium">Available for purchase</span>
                  </label>
                </div>
                <div className="flex space-x-3 pt-4">
                  <button type="submit" className="flex-1 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700">
                    {editingEbook ? 'Update' : 'Add'} Ebook
                  </button>
                  <button type="button" onClick={() => { setShowForm(false); setEditingEbook(null); resetForm(); }} className="flex-1 bg-gray-200 text-gray-700 px-4 py-2 rounded-lg hover:bg-gray-300">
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

export default Ebooks;