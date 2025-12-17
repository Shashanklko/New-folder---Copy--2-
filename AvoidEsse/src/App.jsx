import { BrowserRouter as Router, Routes, Route, useLocation, Navigate } from "react-router-dom";
import Dashboard from "./pages/Dashboard";
import Landing from "./pages/Landing";
import DistrictWise from "./pages/DistrictWise";
import Reports from "./pages/Reports";
import Alerts from "./pages/Alerts";
import Settings from "./pages/Settings";
import NotFound from "./pages/NotFound";
import Login from "./pages/Login";
import ErrorBoundary from "./components/ErrorBoundary";
import ProtectedRoute from "./components/ProtectedRoute";
import { AuthProvider } from "./context/AuthContext";
import { ThemeProvider } from "./context/ThemeContext";

// Navbar removed per new layout
import Sidebar from "./components/layout/Sidebar";

function Shell() {
  const location = useLocation();
  const isLanding = location.pathname === "/landing";
  const isLogin = location.pathname === "/login";
  const containerClass = isLanding ? "bg-slate-100" : "app-shell bg-slate-100";
  const contentClass = isLanding ? "flex-1 flex flex-col" : "flex-1 flex flex-col app-content";
  
  // Don't show sidebar on login or landing pages
  if (isLogin || isLanding) {
    return (
      <div className={containerClass}>
        <div className={contentClass}>
          <main className={isLanding ? "flex-1 p-0" : "flex-1"}>
            <Routes>
              <Route path="/login" element={<Login />} />
              <Route path="/landing" element={<Landing />} />
              <Route path="*" element={<Navigate to="/login" replace />} />
            </Routes>
          </main>
        </div>
      </div>
    );
  }
  
  return (
    <div className={containerClass}>
      <div className="app-sidebar">
        <Sidebar />
      </div>

      <div className={contentClass}>
        <main className="flex-1 p-6">
          <Routes>
            <Route path="/" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
            <Route path="/district" element={<ProtectedRoute><DistrictWise /></ProtectedRoute>} />
            <Route path="/reports" element={<ProtectedRoute><Reports /></ProtectedRoute>} />
            <Route path="/alerts" element={<ProtectedRoute><Alerts /></ProtectedRoute>} />
            <Route path="/settings" element={<ProtectedRoute><Settings /></ProtectedRoute>} />
            <Route path="*" element={<NotFound />} />
          </Routes>
        </main>
      </div>
    </div>
  );
}

function App() {
  return (
    <ErrorBoundary>
      <ThemeProvider>
        <AuthProvider>
          <Router>
            <Shell />
          </Router>
        </AuthProvider>
      </ThemeProvider>
    </ErrorBoundary>
  );
}

export default App;
