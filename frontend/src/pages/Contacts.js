import React, { useEffect, useState } from 'react';
import axios from '../api/axios';
import { Search, Eye, Send, Mail } from 'lucide-react';

const Contacts = () => {
  const [contacts, setContacts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [selectedContact, setSelectedContact] = useState(null);
  const [showReply, setShowReply] = useState(false);
  const [replyMessage, setReplyMessage] = useState('');
  const [sending, setSending] = useState(false);

  useEffect(() => {
    fetchContacts();
  }, [search, statusFilter]);

  const fetchContacts = async () => {
    try {
      const params = {};
      if (search) params.search = search;
      if (statusFilter) params.status_filter = statusFilter;
      
      const response = await axios.get('/contacts', { params });
      setContacts(response.data);
    } catch (error) {
      console.error('Error:', error);
    } finally {
      setLoading(false);
    }
  };

  const updateStatus = async (id, status) => {
    try {
      await axios.patch(`/contacts/${id}`, { status });
      fetchContacts();
      if (selectedContact && selectedContact.id === id) {
        setSelectedContact({...selectedContact, status});
      }
    } catch (error) {
      alert('Failed to update status');
    }
  };

  const viewContact = async (id) => {
    try {
      const response = await axios.get(`/contacts/${id}`);
      setSelectedContact(response.data);
      if (response.data.status === 'new') {
        updateStatus(id, 'read');
      }
    } catch (error) {
      alert('Failed to load details');
    }
  };

  const sendReply = async () => {
    if (!replyMessage.trim()) {
      alert('Please enter a message');
      return;
    }

    setSending(true);
    try {
      await axios.post('/email/send', {
        to_email: selectedContact.email,
        subject: `Re: ${selectedContact.subject}`,
        message: replyMessage
      });
      
      await updateStatus(selectedContact.id, 'replied');
      alert('Reply sent successfully!');
      setShowReply(false);
      setReplyMessage('');
      setSelectedContact(null);
    } catch (error) {
      alert('Failed to send reply: ' + (error.response?.data?.detail || error.message));
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-gray-900">Contact Messages</h1>
      </div>

      <div className="bg-white rounded-lg shadow-sm p-4 border">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" size={20} />
            <input
              type="text"
              placeholder="Search by name, email, subject..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-10 pr-4 py-2 border rounded-lg"
            />
          </div>
          <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)} className="px-4 py-2 border rounded-lg">
            <option value="">All Statuses</option>
            <option value="new">New</option>
            <option value="read">Read</option>
            <option value="replied">Replied</option>
          </select>
          <div className="text-sm text-gray-600 flex items-center">
            <Mail size={16} className="mr-2" />
            {contacts.length} messages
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
                  <th className="text-left py-3 px-4 text-sm font-semibold">Status</th>
                  <th className="text-left py-3 px-4 text-sm font-semibold">Name</th>
                  <th className="text-left py-3 px-4 text-sm font-semibold">Email</th>
                  <th className="text-left py-3 px-4 text-sm font-semibold">Subject</th>
                  <th className="text-left py-3 px-4 text-sm font-semibold">Date</th>
                  <th className="text-left py-3 px-4 text-sm font-semibold">Actions</th>
                </tr>
              </thead>
              <tbody>
                {contacts.map((contact) => (
                  <tr key={contact.id} className={`border-b hover:bg-gray-50 ${contact.status === 'new' ? 'bg-blue-50' : ''}`}>
                    <td className="py-3 px-4">
                      <span className={`px-2 py-1 text-xs rounded-full ${
                        contact.status === 'replied' ? 'bg-green-100 text-green-700' :
                        contact.status === 'read' ? 'bg-blue-100 text-blue-700' :
                        'bg-yellow-100 text-yellow-700'
                      }`}>
                        {contact.status}
                      </span>
                    </td>
                    <td className="py-3 px-4 text-sm font-semibold">{contact.full_name}</td>
                    <td className="py-3 px-4 text-sm">{contact.email}</td>
                    <td className="py-3 px-4 text-sm">{contact.subject}</td>
                    <td className="py-3 px-4 text-sm text-gray-600">{new Date(contact.submitted_at).toLocaleDateString()}</td>
                    <td className="py-3 px-4">
                      <button onClick={() => viewContact(contact.id)} className="text-blue-600 hover:text-blue-800">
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

      {selectedContact && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full mx-4 max-h-[90vh] overflow-y-auto">
            <div className="p-6">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-2xl font-bold">Contact Message</h2>
                <button onClick={() => { setSelectedContact(null); setShowReply(false); }} className="text-gray-400 hover:text-gray-600 text-2xl">×</button>
              </div>
              
              {!showReply ? (
                <>
                  <div className="space-y-4">
                    <div className="grid grid-cols-2 gap-4">
                      <div><p className="text-sm text-gray-600">Name</p><p className="font-semibold">{selectedContact.full_name}</p></div>
                      <div><p className="text-sm text-gray-600">Email</p><p className="font-semibold">{selectedContact.email}</p></div>
                      <div><p className="text-sm text-gray-600">Subject</p><p className="font-semibold">{selectedContact.subject}</p></div>
                      <div><p className="text-sm text-gray-600">Status</p><p className="font-semibold">{selectedContact.status}</p></div>
                    </div>
                    <div>
                      <p className="text-sm text-gray-600 mb-2">Message</p>
                      <div className="bg-gray-50 p-4 rounded-lg border">
                        <p className="text-gray-900 whitespace-pre-wrap">{selectedContact.message}</p>
                      </div>
                    </div>
                    <div className="flex space-x-3">
                      <button
                        onClick={() => setShowReply(true)}
                        className="flex-1 flex items-center justify-center space-x-2 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
                      >
                        <Send size={18} />
                        <span>Reply</span>
                      </button>
                      <button
                        onClick={() => updateStatus(selectedContact.id, selectedContact.status === 'read' ? 'new' : 'read')}
                        className="flex-1 bg-gray-200 text-gray-700 px-4 py-2 rounded-lg hover:bg-gray-300"
                      >
                        Mark as {selectedContact.status === 'read' ? 'New' : 'Read'}
                      </button>
                    </div>
                  </div>
                </>
              ) : (
                <div className="space-y-4">
                  <div className="bg-gray-50 p-4 rounded-lg border">
                    <p className="text-sm text-gray-600 mb-1">To: {selectedContact.email}</p>
                    <p className="text-sm text-gray-600">Subject: Re: {selectedContact.subject}</p>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Your Reply</label>
                    <textarea
                      value={replyMessage}
                      onChange={(e) => setReplyMessage(e.target.value)}
                      rows={8}
                      className="w-full border rounded-lg p-3 focus:ring-2 focus:ring-blue-500"
                      placeholder="Type your reply here..."
                    />
                  </div>
                  <div className="flex space-x-3">
                    <button
                      onClick={sendReply}
                      disabled={sending}
                      className="flex-1 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 disabled:bg-blue-400"
                    >
                      {sending ? 'Sending...' : 'Send Reply'}
                    </button>
                    <button
                      onClick={() => setShowReply(false)}
                      className="flex-1 bg-gray-200 text-gray-700 px-4 py-2 rounded-lg hover:bg-gray-300"
                    >
                      Cancel
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Contacts;