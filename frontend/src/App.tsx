import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import './index.css';
import { AuthProvider, useAuth } from './context/AuthContext';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import TypingInterface from './components/TypingInterface';
import SkillDashboard from './components/SkillDashboard';
import { Keyboard, BarChart3, LogOut } from 'lucide-react';
import { useState } from 'react';

// Protected Route Component
function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { user, isLoading } = useAuth();

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-[3px] border-slate-200 border-t-blue-600"></div>
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  return <>{children}</>;
}

// Main App Component
function MainApp() {
  const { user, logout } = useAuth();
  const [showDashboard, setShowDashboard] = useState(false);

  if (!user) {
    return <Navigate to="/login" />;
  }

  return (
    <div className="min-h-screen flex flex-col items-center justify-center py-16 px-6 bg-[var(--bg-page)] animate-fade-in">
      {/* Header */}
      <header className="w-full max-w-5xl mb-14 flex flex-col md:flex-row items-center justify-between gap-6">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-xl bg-white border border-slate-200 shadow-sm flex items-center justify-center text-[var(--primary)]">
            <Keyboard className="w-6 h-6" />
          </div>
          <div className="text-center md:text-left">
            <h1 className="text-2xl font-bold text-[var(--text-primary)] tracking-tight">
              TypeFlow
            </h1>
            <p className="text-[var(--text-secondary)] text-sm font-medium">
              Welcome, {user.username}!
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          {/* View Stats Button */}
          <button
            onClick={() => setShowDashboard(true)}
            className="flex items-center gap-2 px-4 py-2 bg-white border border-slate-200 rounded-lg hover:bg-slate-50 transition-colors shadow-sm"
          >
            <BarChart3 className="w-4 h-4 text-blue-600" />
            <span className="text-sm font-semibold text-slate-700">View Stats</span>
          </button>

          {/* Logout Button */}
          <button
            onClick={logout}
            className="flex items-center gap-2 px-4 py-2 bg-white border border-slate-200 rounded-lg hover:bg-red-50 hover:border-red-200 transition-colors shadow-sm"
          >
            <LogOut className="w-4 h-4 text-slate-600" />
            <span className="text-sm font-semibold text-slate-700">Logout</span>
          </button>

          {/* Status indicator */}
          <div className="flex items-center gap-2 px-3 py-1.5 bg-white border border-slate-200 rounded-full shadow-sm">
            <div className="relative flex h-2.5 w-2.5">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-emerald-500"></span>
            </div>
            <span className="text-xs font-semibold text-slate-600 uppercase tracking-wide">Online</span>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="w-full max-w-5xl">
        <div className="w-full">
          <TypingInterface
            userId={user.id}
            onSessionEnd={(stats) => {
              console.log('Session completed:', stats);
            }}
          />
        </div>
      </main>

      {/* Footer */}
      <footer className="mt-16 text-center">
        <p className="text-[var(--text-muted)] text-sm font-medium">
          Adaptive Learning Platform • v2.0.0 with Authentication
        </p>
      </footer>

      {/* Skill Dashboard Modal */}
      {showDashboard && (
        <SkillDashboard userId={user.id} onClose={() => setShowDashboard(false)} />
      )}
    </div>
  );
}

// Root App with Router
function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route
            path="/"
            element={
              <ProtectedRoute>
                <MainApp />
              </ProtectedRoute>
            }
          />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
