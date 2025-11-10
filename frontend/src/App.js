import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import Layout from './components/Layout';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Conferences from './pages/Conferences';
import Trainings from './pages/Trainings';
import './App.css';

const MoreLife = () => (
  <div className="bg-white rounded-lg shadow-sm p-6">
    <h1 className="text-3xl font-bold mb-4">MoreLife Sessions</h1>
    <p className="text-gray-600">Manage MoreLife session registrations here.</p>
  </div>
);

const Ebooks = () => (
  <div className="bg-white rounded-lg shadow-sm p-6">
    <h1 className="text-3xl font-bold mb-4">Ebook Management</h1>
    <p className="text-gray-600">Manage ebook catalog and purchases.</p>
  </div>
);

const Contacts = () => (
  <div className="bg-white rounded-lg shadow-sm p-6">
    <h1 className="text-3xl font-bold mb-4">Contact Messages</h1>
    <p className="text-gray-600">View and respond to contact form submissions.</p>
  </div>
);

const Subscribers = () => (
  <div className="bg-white rounded-lg shadow-sm p-6">
    <h1 className="text-3xl font-bold mb-4">Newsletter Subscribers</h1>
    <p className="text-gray-600">Manage newsletter subscriber list.</p>
  </div>
);

const Announcements = () => (
  <div className="bg-white rounded-lg shadow-sm p-6">
    <h1 className="text-3xl font-bold mb-4">Announcements</h1>
    <p className="text-gray-600">Create and manage website announcements.</p>
  </div>
);

const Payments = () => (
  <div className="bg-white rounded-lg shadow-sm p-6">
    <h1 className="text-3xl font-bold mb-4">Payment Verification</h1>
    <p className="text-gray-600">Verify Paystack payments and manage transactions.</p>
  </div>
);

const Admins = () => (
  <div className="bg-white rounded-lg shadow-sm p-6">
    <h1 className="text-3xl font-bold mb-4">Admin Management</h1>
    <p className="text-gray-600">Manage admin users and permissions.</p>
  </div>
);

const Config = () => (
  <div className="bg-white rounded-lg shadow-sm p-6">
    <h1 className="text-3xl font-bold mb-4">Site Configuration</h1>
    <p className="text-gray-600">Update site settings and configuration.</p>
  </div>
);

const ProtectedRoute = ({ children }) => {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  return <Layout>{children}</Layout>;
};

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
          <Route path="/conferences" element={<ProtectedRoute><Conferences /></ProtectedRoute>} />
          <Route path="/trainings" element={<ProtectedRoute><Trainings /></ProtectedRoute>} />
          <Route path="/morelife" element={<ProtectedRoute><MoreLife /></ProtectedRoute>} />
          <Route path="/ebooks" element={<ProtectedRoute><Ebooks /></ProtectedRoute>} />
          <Route path="/contacts" element={<ProtectedRoute><Contacts /></ProtectedRoute>} />
          <Route path="/subscribers" element={<ProtectedRoute><Subscribers /></ProtectedRoute>} />
          <Route path="/announcements" element={<ProtectedRoute><Announcements /></ProtectedRoute>} />
          <Route path="/payments" element={<ProtectedRoute><Payments /></ProtectedRoute>} />
          <Route path="/admins" element={<ProtectedRoute><Admins /></ProtectedRoute>} />
          <Route path="/config" element={<ProtectedRoute><Config /></ProtectedRoute>} />
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
