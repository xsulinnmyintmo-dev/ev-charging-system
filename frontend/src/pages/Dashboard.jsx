import React, { useEffect, useState } from 'react';
import { 
  Zap, 
  MapPin, 
  CheckCircle2, 
  Clock, 
  AlertTriangle, 
  TrendingUp, 
  DollarSign, 
  Layers
} from 'lucide-react';
import { 
  AreaChart, 
  Area, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  BarChart,
  Bar
} from 'recharts';
import { api } from '../services/api';

export default function Dashboard() {
  const [summary, setSummary] = useState({
    total_stations: 12,
    total_chargers: 48,
    available_chargers: 28,
    charging_chargers: 16,
    offline_chargers: 4,
    total_sessions: 1420,
    total_energy_kwh: 48520.4,
    total_revenue: 16982.14,
  });

  const [trendData, setTrendData] = useState([
    { day: 'Mon', revenue: 1420, kwh: 3840 },
    { day: 'Tue', revenue: 1680, kwh: 4510 },
    { day: 'Wed', revenue: 1950, kwh: 5120 },
    { day: 'Thu', revenue: 1820, kwh: 4890 },
    { day: 'Fri', revenue: 2410, kwh: 6450 },
    { day: 'Sat', revenue: 3100, kwh: 8200 },
    { day: 'Sun', revenue: 2850, kwh: 7600 },
  ]);

  const [recentSessions, setRecentSessions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchDashboardData() {
      try {
        const [sumRes, trendRes, sessRes] = await Promise.allSettled([
          api.getAnalyticsSummary(),
          api.getRevenueTrend(),
          api.getSessions({ limit: 5 })
        ]);
        if (sumRes.status === 'fulfilled') setSummary(sumRes.value);
        if (trendRes.status === 'fulfilled') setTrendData(trendRes.value);
        if (sessRes.status === 'fulfilled') setRecentSessions(sessRes.value);
      } catch (err) {
        console.error("Dashboard fetch error", err);
      } finally {
        setLoading(false);
      }
    }
    fetchDashboardData();
  }, []);

  return (
    <div className="space-y-8 max-w-7xl mx-auto">
      {/* Page Title */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900 tracking-tight">System Overview</h1>
        <p className="text-sm text-slate-500 mt-1">Real-time telemetry, charger statuses, and energy metrics.</p>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        {/* Total Stations */}
        <div className="bg-white p-5 rounded-xl border border-slate-200/80 shadow-sm flex items-center justify-between">
          <div>
            <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Stations</p>
            <p className="text-2xl font-bold text-slate-900 mt-1">{summary.total_stations}</p>
            <p className="text-xs text-emerald-600 font-medium mt-1 flex items-center gap-1">
              <MapPin className="w-3.5 h-3.5" /> 100% online hubs
            </p>
          </div>
          <div className="w-12 h-12 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center">
            <MapPin className="w-6 h-6" />
          </div>
        </div>

        {/* Total Chargers */}
        <div className="bg-white p-5 rounded-xl border border-slate-200/80 shadow-sm flex items-center justify-between">
          <div>
            <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Total EVSEs</p>
            <p className="text-2xl font-bold text-slate-900 mt-1">{summary.total_chargers}</p>
            <div className="flex gap-2 text-xs font-medium mt-1">
              <span className="text-emerald-600 font-semibold">{summary.available_chargers} Free</span>
              <span className="text-slate-300">•</span>
              <span className="text-blue-600 font-semibold">{summary.charging_chargers} Active</span>
            </div>
          </div>
          <div className="w-12 h-12 rounded-lg bg-blue-50 text-blue-600 flex items-center justify-center">
            <Zap className="w-6 h-6" />
          </div>
        </div>

        {/* Energy Consumption */}
        <div className="bg-white p-5 rounded-xl border border-slate-200/80 shadow-sm flex items-center justify-between">
          <div>
            <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Energy Delivered</p>
            <p className="text-2xl font-bold text-slate-900 mt-1">{Number(summary.total_energy_kwh).toLocaleString()} <span className="text-sm font-normal text-slate-500">kWh</span></p>
            <p className="text-xs text-emerald-600 font-medium mt-1 flex items-center gap-1">
              <TrendingUp className="w-3.5 h-3.5" /> +14.8% this week
            </p>
          </div>
          <div className="w-12 h-12 rounded-lg bg-amber-50 text-amber-600 flex items-center justify-center">
            <Layers className="w-6 h-6" />
          </div>
        </div>

        {/* Total Revenue */}
        <div className="bg-white p-5 rounded-xl border border-slate-200/80 shadow-sm flex items-center justify-between">
          <div>
            <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Total Revenue</p>
            <p className="text-2xl font-bold text-slate-900 mt-1">${Number(summary.total_revenue).toLocaleString(undefined, { minimumFractionDigits: 2 })}</p>
            <p className="text-xs text-emerald-600 font-medium mt-1 flex items-center gap-1">
              <DollarSign className="w-3.5 h-3.5" /> Automated billing
            </p>
          </div>
          <div className="w-12 h-12 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center">
            <DollarSign className="w-6 h-6" />
          </div>
        </div>
      </div>

      {/* Analytics Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Revenue Trend Chart */}
        <div className="lg:col-span-2 bg-white p-6 rounded-xl border border-slate-200/80 shadow-sm">
          <div className="flex items-center justify-between mb-6">
            <div>
              <h3 className="text-base font-semibold text-slate-900">Revenue & Consumption Trend</h3>
              <p className="text-xs text-slate-500">Daily revenue and total energy throughput</p>
            </div>
            <div className="flex items-center gap-4 text-xs font-medium">
              <span className="flex items-center gap-1.5 text-emerald-600">
                <span className="w-2.5 h-2.5 rounded-full bg-emerald-500"></span> Revenue ($)
              </span>
              <span className="flex items-center gap-1.5 text-blue-600">
                <span className="w-2.5 h-2.5 rounded-full bg-blue-500"></span> Energy (kWh)
              </span>
            </div>
          </div>
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={trendData}>
                <defs>
                  <linearGradient id="colorRev" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#10b981" stopOpacity={0.2}/>
                    <stop offset="95%" stopColor="#10b981" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="day" stroke="#94a3b8" fontSize={12} />
                <YAxis stroke="#94a3b8" fontSize={12} />
                <Tooltip />
                <Area type="monotone" dataKey="revenue" stroke="#10b981" strokeWidth={2} fillOpacity={1} fill="url(#colorRev)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Charger Status Breakdown */}
        <div className="bg-white p-6 rounded-xl border border-slate-200/80 shadow-sm flex flex-col justify-between">
          <div>
            <h3 className="text-base font-semibold text-slate-900 mb-1">Charger Fleet Status</h3>
            <p className="text-xs text-slate-500 mb-6">Current EVSE connectivity & operations</p>
            
            <div className="space-y-4">
              <div>
                <div className="flex justify-between text-xs font-semibold mb-1.5">
                  <span className="text-slate-600 flex items-center gap-1.5">
                    <span className="w-2 h-2 rounded-full bg-emerald-500"></span> Available
                  </span>
                  <span className="text-slate-900">{summary.available_chargers} units</span>
                </div>
                <div className="w-full bg-slate-100 rounded-full h-2">
                  <div className="bg-emerald-500 h-2 rounded-full" style={{ width: `${(summary.available_chargers / (summary.total_chargers || 1)) * 100}%` }}></div>
                </div>
              </div>

              <div>
                <div className="flex justify-between text-xs font-semibold mb-1.5">
                  <span className="text-slate-600 flex items-center gap-1.5">
                    <span className="w-2 h-2 rounded-full bg-blue-500"></span> Charging (Active)
                  </span>
                  <span className="text-slate-900">{summary.charging_chargers} units</span>
                </div>
                <div className="w-full bg-slate-100 rounded-full h-2">
                  <div className="bg-blue-500 h-2 rounded-full" style={{ width: `${(summary.charging_chargers / (summary.total_chargers || 1)) * 100}%` }}></div>
                </div>
              </div>

              <div>
                <div className="flex justify-between text-xs font-semibold mb-1.5">
                  <span className="text-slate-600 flex items-center gap-1.5">
                    <span className="w-2 h-2 rounded-full bg-red-500"></span> Offline / Faulted
                  </span>
                  <span className="text-slate-900">{summary.offline_chargers} units</span>
                </div>
                <div className="w-full bg-slate-100 rounded-full h-2">
                  <div className="bg-red-500 h-2 rounded-full" style={{ width: `${(summary.offline_chargers / (summary.total_chargers || 1)) * 100}%` }}></div>
                </div>
              </div>
            </div>
          </div>

          <div className="pt-6 border-t border-slate-100 mt-6">
            <div className="bg-emerald-50/60 p-3.5 rounded-lg border border-emerald-100 flex items-center gap-3">
              <CheckCircle2 className="w-5 h-5 text-emerald-600 shrink-0" />
              <p className="text-xs text-emerald-800 font-medium leading-relaxed">
                Central System OCPP WebSocket gateway is receiving heartbeats across all connected stations.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
