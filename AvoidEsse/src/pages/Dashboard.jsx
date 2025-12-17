import { motion } from "framer-motion";
import RiskCard from "../components/cards/RiskCard";
import AlertsPanel from "../components/panels/AlertsPanel";
import AnimatedCard from "../components/AnimatedCard";
import RadarMap from "../components/map/RadarMap";
import TimeSeriesChart from "../components/charts/TimeSeriesChart";
import IndicatorsChart from "../components/charts/IndicatorsChart";
import Chart3D from "../components/charts/Chart3D";
import { AlertsAPI, SummaryAPI } from "../api/endpoints";
import { useEffect, useState } from "react";
import websocketService from "../services/websocket";

export default function Dashboard() {
  const [alerts, setAlerts] = useState([]);
  const [summary, setSummary] = useState([]);
  const [loading, setLoading] = useState(true);

  // WebSocket connection for real-time updates (non-blocking)
  useEffect(() => {
    const topic = "/topic/new-summary";
    
    const handleNewSummary = (newSummary) => {
      try {
        console.log("📨 New summary received via WebSocket:", newSummary);
        
        // Update summary list
        setSummary((prev) => {
          const exists = prev.some((s) => s.id === newSummary.id);
          if (!exists) {
            return [...prev, newSummary];
          }
          return prev.map((s) => (s.id === newSummary.id ? newSummary : s));
        });

        // Update alerts if risk threshold is met
        if (newSummary.outbreakRiskScore >= 0.4) {
          const riskLevel =
            newSummary.outbreakRiskScore >= 0.8
              ? "HIGH"
              : newSummary.outbreakRiskScore >= 0.6
              ? "MEDIUM"
              : "LOW";

          const riskPercentage = (newSummary.outbreakRiskScore * 100).toFixed(0);

          const newAlert = {
            id: newSummary.id,
            message: `🚨 ${newSummary.district} - ${newSummary.diagnosis} detected! Risk: ${riskPercentage}% (${riskLevel}) - ${newSummary.hospitalCaseCount} cases, ${newSummary.severeCaseCount} severe`,
            district: newSummary.district,
            riskScore: newSummary.outbreakRiskScore,
            cases: newSummary.hospitalCaseCount,
            severe: newSummary.severeCaseCount,
            date: newSummary.date,
            disease: newSummary.diagnosis,
            riskLevel,
          };

          setAlerts((prev) => {
            const exists = prev.some((a) => a.id === newAlert.id);
            if (!exists) {
              return [newAlert, ...prev];
            }
            return prev.map((a) => (a.id === newAlert.id ? newAlert : a));
          });
        }
      } catch (error) {
        console.error("Error processing WebSocket message:", error);
      }
    };

    // Try to connect WebSocket (non-blocking - won't crash if backend is down)
    try {
      websocketService.connect(
        () => {
          websocketService.subscribe(topic, handleNewSummary);
        },
        (error) => {
          console.warn("WebSocket connection failed (backend may not be running):", error);
          // Don't throw - allow page to render without WebSocket
        }
      );
    } catch (error) {
      console.warn("WebSocket initialization failed:", error);
      // Continue without WebSocket
    }

    // Cleanup on unmount
    return () => {
      try {
        websocketService.unsubscribe(topic);
      } catch (error) {
        console.warn("Error unsubscribing from WebSocket:", error);
      }
    };
  }, []);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);

        // Fetch Alerts + Summary in parallel
        // Use Promise.allSettled to handle partial failures gracefully
        const [alertsResult, summaryResult] = await Promise.allSettled([
          AlertsAPI.list({ threshold: 0.4 }).catch(err => {
            console.warn("Failed to fetch alerts:", err);
            return [];
          }),
          SummaryAPI.getLatest().catch(err => {
            console.warn("Failed to fetch summary:", err);
            return [];
          }),
        ]);

        const alertsRes = alertsResult.status === 'fulfilled' ? alertsResult.value : [];
        const summaryRes = summaryResult.status === 'fulfilled' ? summaryResult.value : [];

        // Transform alerts for frontend
        const transformedAlerts = (alertsRes || []).map((alert, index) => {
          const riskLevel =
            alert.outbreakRiskScore >= 0.8
              ? "HIGH"
              : alert.outbreakRiskScore >= 0.6
              ? "MEDIUM"
              : "LOW";

          const riskPercentage = (alert.outbreakRiskScore * 100).toFixed(0);

          return {
            id: alert.id || index + 1,
            message: `🚨 ${alert.district} - ${alert.diagnosis} detected! Risk: ${riskPercentage}% (${riskLevel}) - ${alert.hospitalCaseCount} cases, ${alert.severeCaseCount} severe`,
            district: alert.district,
            riskScore: alert.outbreakRiskScore,
            cases: alert.hospitalCaseCount,
            severe: alert.severeCaseCount,
            date: alert.date,
            disease: alert.diagnosis,
            riskLevel,
          };
        });

        setAlerts(transformedAlerts);
        setSummary(summaryRes || []);
      } catch (err) {
        console.error("Data fetch failed:", err);
        // Set empty arrays on error so page still renders
        setAlerts([]);
        setSummary([]);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  // ====== AGGREGATED METRICS ======
  const totalCases = summary.reduce((sum, item) => sum + (item.hospitalCaseCount || 0), 0);
  const totalSevereCases = summary.reduce((sum, item) => sum + (item.severeCaseCount || 0), 0);
  const totalPharmaSales = summary.reduce((sum, item) => sum + (item.pharmaSalesCount || 0), 0);
  const totalNegativePosts = summary.reduce((sum, item) => sum + (item.negativePostsCount || 0), 0);

  const avgRiskScore =
    summary.length > 0
      ? Math.round(
          (summary.reduce((sum, item) => sum + (item.outbreakRiskScore || 0), 0) /
            summary.length) *
            100
        )
      : 0;

  if (loading) {
    return (
      <motion.div
        className="min-h-screen flex items-center justify-center bg-gradient-to-br from-indigo-50 via-purple-50 to-pink-50"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
      >
        <div className="text-center">
          <motion.div
            className="w-16 h-16 mx-auto mb-6"
            animate={{ rotate: 360 }}
            transition={{ duration: 1, repeat: Infinity, ease: "linear" }}
          >
            <div className="w-full h-full border-4 border-indigo-200 border-t-indigo-600 rounded-full"></div>
          </motion.div>
          <motion.p
            className="text-gray-700 font-semibold text-lg"
            animate={{ opacity: [0.5, 1, 0.5] }}
            transition={{ duration: 1.5, repeat: Infinity }}
          >
            Loading dashboard...
          </motion.p>
        </div>
      </motion.div>
    );
  }

  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.1,
        delayChildren: 0.2
      }
    }
  };

  const cardVariants = {
    hidden: { y: 20, opacity: 0 },
    visible: {
      y: 0,
      opacity: 1,
      transition: {
        type: 'spring',
        stiffness: 100,
        damping: 15
      }
    }
  };

  return (
    <motion.div
      className="relative grid grid-cols-1 md:grid-cols-3 gap-6 p-6 min-h-screen overflow-hidden dark:bg-gray-900"
      style={{
        backgroundImage: "url('/dashboard-bg.webp')",
        backgroundSize: "cover",
        backgroundPosition: "center",
        backgroundAttachment: "fixed",
      }}
      variants={containerVariants}
      initial="hidden"
      animate="visible"
    >
      {/* Animated Background Overlay */}
      <motion.div
        className="absolute inset-0 bg-gradient-to-br from-white/70 via-white/60 to-white/50 dark:from-gray-900/80 dark:via-gray-800/70 dark:to-gray-900/60 pointer-events-none"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 1 }}
      />
      
      {/* Floating Particles Effect */}
      {[...Array(5)].map((_, i) => (
        <motion.div
          key={i}
          className="absolute w-2 h-2 bg-indigo-400/30 rounded-full"
          style={{
            left: `${20 + i * 15}%`,
            top: `${10 + i * 20}%`,
          }}
          animate={{
            y: [0, -30, 0],
            opacity: [0.3, 0.6, 0.3],
            scale: [1, 1.5, 1],
          }}
          transition={{
            duration: 3 + i,
            repeat: Infinity,
            ease: "easeInOut",
          }}
        />
      ))}

      {/* LEFT SIDE – Stats + Map */}
      <motion.div className="md:col-span-2 space-y-6 relative z-10" variants={cardVariants}>
        {/* Risk Cards */}
        <motion.section variants={cardVariants}>
          <motion.div
            className="flex items-center justify-between mb-4"
            initial={{ x: -20, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            transition={{ delay: 0.3 }}
          >
            <h3 className="text-slate-700 dark:text-gray-200 font-bold text-2xl bg-gradient-to-r from-indigo-600 to-purple-600 dark:from-indigo-400 dark:to-purple-400 bg-clip-text text-transparent">
              Health Monitoring Dashboard
            </h3>
            <motion.span
              className="text-xs bg-gradient-to-r from-indigo-500 to-purple-600 text-white px-3 py-1.5 rounded-full font-semibold shadow-lg"
              animate={{
                scale: [1, 1.05, 1],
                boxShadow: [
                  "0 4px 6px rgba(99, 102, 241, 0.3)",
                  "0 8px 12px rgba(99, 102, 241, 0.5)",
                  "0 4px 6px rgba(99, 102, 241, 0.3)"
                ]
              }}
              transition={{
                duration: 2,
                repeat: Infinity,
                ease: "easeInOut"
              }}
            >
              🔴 Live Data
            </motion.span>
          </motion.div>
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            {[
              { title: "Total Cases", value: totalCases, status: totalCases > 100 ? "high" : totalCases > 50 ? "medium" : "low" },
              { title: "Severe Cases", value: totalSevereCases, status: totalSevereCases > 20 ? "high" : totalSevereCases > 10 ? "medium" : "low" },
              { title: "Medicine Sales", value: totalPharmaSales, status: totalPharmaSales > 500 ? "high" : totalPharmaSales > 200 ? "medium" : "low" },
              { title: "Outbreak Risk", value: `${avgRiskScore}%`, status: avgRiskScore >= 70 ? "high" : avgRiskScore >= 40 ? "medium" : "low" }
            ].map((card, index) => (
              <motion.div
                key={card.title}
                variants={cardVariants}
                initial={{ scale: 0.8, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                transition={{ delay: 0.4 + index * 0.1, type: 'spring', stiffness: 200 }}
                whileHover={{ scale: 1.05, y: -5 }}
              >
                <RiskCard
                  title={card.title}
                  value={card.value.toLocaleString ? card.value.toLocaleString() : card.value}
                  status={card.status}
                  trend="Live Data"
                />
              </motion.div>
            ))}
          </div>
        </motion.section>

        {/* Interactive Map */}
        <motion.div variants={cardVariants} whileHover={{ scale: 1.01 }}>
          <AnimatedCard delay={0.2} className="glass-card hover:shadow-2xl transition-shadow duration-300">
            <h4 className="section-title">North-Eastern States Health Map</h4>
            <RadarMap points={alerts} />
          </AnimatedCard>
        </motion.div>

        {/* Trend Analysis */}
        <motion.div variants={cardVariants} whileHover={{ scale: 1.01 }}>
          <AnimatedCard delay={0.3} className="glass-card hover:shadow-2xl transition-shadow duration-300">
            <h4 className="section-title">Trend Analysis</h4>
            <TimeSeriesChart data={summary} />
          </AnimatedCard>
        </motion.div>

        {/* 3D Visualization */}
        <motion.div variants={cardVariants} whileHover={{ scale: 1.01 }}>
          <AnimatedCard delay={0.4} className="glass-card hover:shadow-2xl transition-shadow duration-300">
            <h4 className="section-title">3D Risk Visualization</h4>
            <p className="text-sm text-slate-600 dark:text-gray-400 mb-4">
              Interactive 3D scatter plot showing district risk scores, case counts, and trends
            </p>
            <Chart3D data={summary} />
          </AnimatedCard>
        </motion.div>
      </motion.div>

      {/* RIGHT SIDE – Alerts + Indicators */}
      <motion.div className="space-y-6 relative z-10" variants={cardVariants}>
        <motion.div variants={cardVariants} whileHover={{ scale: 1.02 }}>
          <AlertsPanel alerts={alerts} className="glass-card hover:shadow-2xl transition-shadow duration-300" />
        </motion.div>

        <motion.div variants={cardVariants} whileHover={{ scale: 1.02 }}>
          <AnimatedCard delay={0.4} className="glass-card hover:shadow-2xl transition-shadow duration-300">
            <h4 className="section-title">Additional Indicators</h4>
            {loading ? (
              <motion.div
                className="w-full h-60 bg-gradient-to-br from-gray-100 to-gray-200 rounded-xl flex items-center justify-center"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
              >
                <div className="text-center">
                  <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto mb-4"></div>
                  <div className="text-gray-600 font-medium">Loading indicators...</div>
                </div>
              </motion.div>
            ) : (
              <IndicatorsChart data={summary} />
            )}
          </AnimatedCard>
        </motion.div>
      </motion.div>
    </motion.div>
  );
}
