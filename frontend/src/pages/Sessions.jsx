import React, { useEffect, useState } from 'react';
import { PlayCircle, StopCircle, Clock, BatteryCharging, DollarSign } from 'lucide-react';
import { api } from '../services/api';

export default function Sessions() {
  const [sessions, setSessions] = useState([
    {
      id: 'ses-1',
      session_code: 'SES-99A8B7C1',
      transaction_id: 1001,
      start_time: new Date(Date.now() - 45 * 60 * 1000).toISOString(),
      end_time: null,
      total_kwh: '32.4500',
      total_cost: '12.85',
      status: 'ACTIVE',
      vehicle_id: 'v1',
      connector_id: 'conn1'
    },
    {
      id: 'ses-2',
      session_code: 'SES-11223344',
      transaction_id: 1000,
      start_time: new Date(Date.now() - 120 * 60 * 1000).toISOString(),
      end_time: new Date(Date.now() - 30 * 60 * 1000).toISOString(),
      total_kwh: '58.2000',
      total_cost: '21.87',
      status: 'COMPLETED',
      stop_reason: 'EVDisconnected'
    }
  ]);

  useEffect(() => {
    async function loadSessions() {
      try {
        const data = await api.getSessions();
        if (data && data.length > 0) {
          setSessions(data);
        }
      } catch (err) {
        console.error("Failed to load sessions", err);
      }
    }
    loadSessions();
  }, []);

  const handleStop = async (sessionId) => {
    try {
      await api.stopSession({ session_id: sessionId, stop_reason: 'RemoteStop' });
      alert('Session stopped successfully');
      const updated = await api.getSessions();
      setSessions(updated);
    } catch (err) {
      alert(err.message || 'Error stopping session');
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 tracking-tight">Charging Sessions</h1>
        <p className="text-sm text-slate-500 mt-1">Live transaction monitoring, metering telemetry, and billing records.</p>
      </div>

      <div className="bg-white rounded-xl border border-slate-200/80 shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-slate-500 text-xs uppercase font-semibold border-b border-slate-200">
              <tr>
                <th className="px-6 py-3.5">Session Code</th>
                <th className="px-6 py-3.5">OCPP TxID</th>
                <th className="px-6 py-3.5">Started At</th>
                <th className="px-6 py-3.5">Energy (kWh)</th>
                <th className="px-6 py-3.5">Total Cost</th>
                <th className="px-6 py-3.5">Status</th>
                <th className="px-6 py-3.5 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {sessions.map((sess) => (
                <tr key={sess.id} className="hover:bg-slate-50/70 transition-colors">
                  <td className="px-6 py-4 font-mono font-medium text-slate-900 text-xs">
                    {sess.session_code}
                  </td>
                  <td className="px-6 py-4 text-xs font-mono text-slate-500">
                    #{sess.transaction_id || 'N/A'}
                  </td>
                  <td className="px-6 py-4 text-xs text-slate-600">
                    {new Date(sess.start_time).toLocaleString()}
                  </td>
                  <td className="px-6 py-4 font-semibold text-slate-900">
                    {parseFloat(sess.total_kwh).toFixed(2)} kWh
                  </td>
                  <td className="px-6 py-4 font-semibold text-emerald-600">
                    ${parseFloat(sess.total_cost).toFixed(2)}
                  </td>
                  <td className="px-6 py-4">
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                      sess.status === 'ACTIVE' 
                        ? 'bg-blue-100 text-blue-800 animate-pulse' 
                        : 'bg-slate-100 text-slate-800'
                    }`}>
                      {sess.status}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-right">
                    {sess.status === 'ACTIVE' && (
                      <button
                        onClick={() => handleStop(sess.id)}
                        className="inline-flex items-center gap-1 px-3 py-1 bg-rose-50 hover:bg-rose-100 text-rose-700 border border-rose-200 rounded-md text-xs font-medium transition-colors"
                      >
                        <StopCircle className="w-3.5 h-3.5" />
                        <span>Stop</span>
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
