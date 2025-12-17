import React from "react";
import { motion } from "framer-motion";
import { FaArrowUp, FaArrowDown, FaMinusCircle } from "react-icons/fa";
import AnimatedCard from "../AnimatedCard";

export default function RiskCard({ title, value, status, trend }) {
  // Handle different value formats
  const displayValue = typeof value === 'string' ? value : value?.toLocaleString?.() || '0';
  
  // Determine status if not provided
  const riskStatus = status || "low";

  const statusConfig = {
    high: {
      badge: "bg-gradient-to-r from-red-400 to-red-600 text-white",
      icon: <FaArrowUp className="text-red-500" />,
    },
    medium: {
      badge: "bg-gradient-to-r from-amber-300 to-amber-500 text-white",
      icon: <FaMinusCircle className="text-amber-500" />,
    },
    low: {
      badge: "bg-gradient-to-r from-emerald-400 to-green-600 text-white",
      icon: <FaArrowDown className="text-emerald-500" />,
    },
  };

  const { badge, icon } = statusConfig[riskStatus];

  return (
    <AnimatedCard>
      <motion.div
        whileHover={{ scale: 1.05, y: -5, rotateY: 2 }}
        whileTap={{ scale: 0.98 }}
        transition={{ type: "spring", stiffness: 300, damping: 20 }}
        className="flex flex-col relative overflow-hidden group cursor-pointer"
      >
        {/* Animated Background Gradient */}
        <motion.div
          className={`absolute inset-0 opacity-0 group-hover:opacity-10 transition-opacity duration-300 ${
            riskStatus === 'high' ? 'bg-gradient-to-br from-red-400 to-red-600' :
            riskStatus === 'medium' ? 'bg-gradient-to-br from-amber-400 to-amber-600' :
            'bg-gradient-to-br from-emerald-400 to-green-600'
          }`}
        />
        
        <div className="relative z-10">
          <div className="flex justify-between items-center mb-3">
            <motion.h4
              className="text-slate-700 text-sm font-semibold"
              whileHover={{ scale: 1.05 }}
            >
              {title}
            </motion.h4>
            <motion.span
              className={`text-xs px-3 py-1.5 rounded-full font-bold tracking-wide shadow-lg ${badge}`}
              animate={{
                boxShadow: [
                  "0 2px 4px rgba(0,0,0,0.1)",
                  "0 4px 8px rgba(0,0,0,0.15)",
                  "0 2px 4px rgba(0,0,0,0.1)"
                ]
              }}
              transition={{
                duration: 2,
                repeat: Infinity,
                ease: "easeInOut"
              }}
            >
              {riskStatus.toUpperCase()}
            </motion.span>
          </div>
          
          <motion.div
            className="mt-4 flex items-center space-x-3"
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.2 }}
          >
            <motion.span
              className="text-4xl font-black bg-gradient-to-r from-slate-800 to-slate-600 bg-clip-text text-transparent"
              animate={{
                scale: [1, 1.05, 1]
              }}
              transition={{
                duration: 2,
                repeat: Infinity,
                ease: "easeInOut"
              }}
            >
              {displayValue}
            </motion.span>
            <motion.div
              animate={{
                rotate: [0, 10, -10, 0],
                scale: [1, 1.2, 1]
              }}
              transition={{
                duration: 2,
                repeat: Infinity,
                ease: "easeInOut"
              }}
            >
              {icon}
            </motion.div>
          </motion.div>
          
          <motion.div
            className="text-xs text-slate-500 mt-3 font-medium flex items-center gap-2"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.3 }}
          >
            <motion.span
              className="inline-block w-2 h-2 rounded-full bg-green-500"
              animate={{
                scale: [1, 1.5, 1],
                opacity: [1, 0.5, 1]
              }}
              transition={{
                duration: 1.5,
                repeat: Infinity,
                ease: "easeInOut"
              }}
            />
            {trend || "Live Data"}
          </motion.div>
        </div>
      </motion.div>
    </AnimatedCard>
  );
}
