import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import Layout from './components/Layout';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Conferences from './pages/Conferences';
import Trainings from './pages/Trainings';
import MoreLife from './pages/MoreLife';
import Ebooks from './pages/Ebooks';
import Contacts from './pages/Contacts';
import Subscribers from './pages/Subscribers';
import Announcements from './pages/Announcements';
import Payments from './pages/Payments';
import Admins from './pages/Admins';
import Config from './pages/Config';
import TeamManagement from './pages/TeamManagement';
import Conferences2026 from './pages/Conferences2026';
import ProjectsManagement from './pages/ProjectsManagement';
import './App.css';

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
      <BrowserRouter basename="/admin">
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
          <Route path="/team" element={<ProtectedRoute><TeamManagement /></ProtectedRoute>} />
          <Route path="/conferences-2026" element={<ProtectedRoute><Conferences2026 /></ProtectedRoute>} />
          <Route path="/projects" element={<ProtectedRoute><ProjectsManagement /></ProtectedRoute>} />
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
