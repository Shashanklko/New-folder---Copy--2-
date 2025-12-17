import { NavLink, Link, useNavigate } from "react-router-dom";
import { FiHome, FiMap, FiBarChart2, FiBell, FiSettings, FiLogOut, FiUser, FiSun, FiMoon } from "react-icons/fi";
import { motion } from "framer-motion";
import { useAuth } from "../../context/AuthContext";
import { useTheme } from "../../context/ThemeContext";

const navItems = [
  { to: "/", label: "Dashboard", icon: <FiHome /> },
  { to: "/district", label: "District wise", icon: <FiMap /> },
  { to: "/reports", label: "Reports", icon: <FiBarChart2 /> },
  { to: "/alerts", label: "Alerts", icon: <FiBell /> },
];

export default function Sidebar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const { theme, toggleTheme } = useTheme();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <motion.aside
      initial={{ x: -100, opacity: 0 }}
      animate={{ x: 0, opacity: 1 }}
      transition={{ duration: 0.3 }}
      className="w-64 bg-gradient-to-b from-slate-50 to-slate-100 hidden md:flex flex-col border-r border-slate-200 shadow-lg"
    >
      {/* Logo */}
      <motion.div
        initial={{ y: -20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ delay: 0.1 }}
        className="h-16 flex items-center justify-center border-b border-slate-200 bg-white/50"
      >
        <Link to="/" className="focus:outline-none focus:ring-2 focus:ring-indigo-400 rounded px-2 py-1 flex items-center gap-2 hover:scale-105 transition-transform">
          <img src="/logo-final.png" alt="North-East AquaHealth Monitor" className="h-10 w-10 object-contain" />
          <span className="text-sm font-semibold text-slate-700 hidden md:inline">North-East AquaHealth Monitor</span>
        </Link>
      </motion.div>

      {/* User Info */}
      {user && (
        <motion.div
          initial={{ y: -10, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ delay: 0.2 }}
          className="p-4 border-b border-slate-200 bg-white/30"
        >
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center text-white font-semibold">
              <FiUser />
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-semibold text-slate-700 truncate">{user.username}</p>
              <p className="text-xs text-slate-500 truncate">{user.email}</p>
            </div>
          </div>
        </motion.div>
      )}

      {/* Navigation */}
      <nav className="flex-1 p-4 space-y-2 overflow-y-auto">
        {navItems.map((item, index) => (
          <motion.div
            key={item.to}
            initial={{ x: -20, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            transition={{ delay: 0.1 + index * 0.05 }}
          >
            <NavLink
              to={item.to}
              className={({ isActive }) =>
                `flex items-center gap-3 px-4 py-3 rounded-xl text-slate-700 transition-all group
                hover:bg-gradient-to-r hover:from-indigo-50 hover:to-purple-50 hover:text-indigo-700 hover:shadow-md hover:scale-[1.02]
                ${isActive ? "bg-gradient-to-r from-indigo-500 to-purple-600 text-white shadow-lg scale-[1.02]" : "bg-white/50"}`
              }
            >
              <span className="text-lg group-hover:scale-110 transition-transform">{item.icon}</span>
              <span className="text-base font-medium">{item.label}</span>
            </NavLink>
          </motion.div>
        ))}
      </nav>

      {/* Settings and Logout at bottom */}
      <div className="p-4 border-t border-slate-200 dark:border-gray-700 space-y-2 bg-white/30 dark:bg-gray-800/30">
        {/* Theme Toggle */}
        <motion.button
          onClick={toggleTheme}
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          className="w-full flex items-center gap-3 px-4 py-3 rounded-xl text-slate-700 dark:text-gray-200 bg-white/50 dark:bg-gray-700/50 hover:bg-slate-200/80 dark:hover:bg-gray-600/80 hover:shadow-md transition-all font-medium"
        >
          <span className="text-lg">{theme === 'light' ? <FiMoon /> : <FiSun />}</span>
          <span className="text-base">{theme === 'light' ? 'Dark Mode' : 'Light Mode'}</span>
        </motion.button>
        
        <NavLink
          to="/settings"
          className={({ isActive }) =>
            `flex items-center gap-3 px-4 py-3 rounded-xl text-slate-700 dark:text-gray-200 transition-all group
            hover:bg-slate-200/80 dark:hover:bg-gray-600/80 hover:text-slate-900 dark:hover:text-white hover:shadow-md hover:scale-[1.02]
            ${isActive ? "bg-slate-300 dark:bg-gray-600 text-slate-900 dark:text-white font-semibold shadow-md" : "bg-white/50 dark:bg-gray-700/50"}`
          }
        >
          <span className="text-lg group-hover:rotate-90 transition-transform"><FiSettings /></span>
          <span className="text-base font-medium">Settings</span>
        </NavLink>
        
        <motion.button
          onClick={handleLogout}
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          className="w-full flex items-center gap-3 px-4 py-3 rounded-xl text-red-600 dark:text-red-400 bg-white/50 dark:bg-gray-700/50 hover:bg-red-50 dark:hover:bg-red-900/20 hover:text-red-700 dark:hover:text-red-300 transition-all hover:shadow-md font-medium"
        >
          <span className="text-lg"><FiLogOut /></span>
          <span className="text-base">Logout</span>
        </motion.button>
      </div>
    </motion.aside>
  );
}
