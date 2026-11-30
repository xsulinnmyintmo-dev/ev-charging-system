import React, { useEffect, useState } from 'react';
import { Zap, Play, Square, AlertCircle, RefreshCw, Activity } from 'lucide-react';
import { api } from '../services/api';

export default function Chargers() {
  const [chargers, setChargers] = useState([
    {
      id: '1',
      charger_code: 'CP-001',
      name: 'Terra 184 High-Power',
      manufacturer: 'ABB',
      model: 'Terra 184',
      serial_number: 'ABB-T184-998811',
      status: 'Available',
      ocpp_protocol: 'ocpp1.6',
      connectors: [
        { id: 'conn1', connector_index: 1, connector_type: 'CCS2', max_power_kw: 180, status: 'Available' },
        { id: 'conn2', connector_index: 2, connector_type: 'CHAdeMO', max_power_kw: 60, status: 'Available' }
      ]
    },
    {
      id: '2',
      charger_code: 'CP-002',
      name: 'Alpitronic Hypercharger HYC300',
      manufacturer: 'Alpitronic',
      model: 'HYC300',
      serial_number: 'ALP-HYC-774422',
      status: 'Charging',
      ocpp_protocol: 'ocpp1.6',
      connectors: [
        { id: 'conn3', connector_index: 1, connector_type: 'CCS2', max_power_kw: 300, status: 'Charging' }
      ]
    },
    {
      id: '3',
      charger_code: 'CP-003',
      name: 'Delta City Charger 50kW',
      manufacturer: 'Delta',
      model: 'DC-Fast-50',
      serial_number: 'DLT-50K-112233',
      status: 'Offline',
      ocpp_protocol: 'ocpp1.6',
      connectors: [
        { id: 'conn4', connector_index: 1, connector_type: 'Type 2', max_power_kw: 22, status: 'Offline' }
      ]
    }
  ]);

  useEffect(() => {
    async function loadChargers() {
      try {
        const data = await api.getChargers();
        if (data && data.length > 0) {
          setChargers(data);
        }
      } catch (err) {
        console.error("Failed to load chargers", err);
      }
    }
    loadChargers();
  }, []);

  const getStatusBadge = (status) => {
    switch (status) {
      case 'Available':
        return <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-800">Available</span>;
      case 'Charging':
        return <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-blue-100 text-blue-800 animate-pulse">Charging</span>;
      case 'Preparing':
        return <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-amber-100 text-amber-800">Preparing</span>;
      default:
        return <span className="px-2.5 py-1 rounded-full text-xs font-semibold bg-rose-100 text-rose-800">{status}</span>;
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 tracking-tight">EV Chargers (EVSEs)</h1>
          <p className="text-sm text-slate-500 mt-1">Live charger telemetry, OCPP connection state, and remote controls.</p>
        </div>
      </div>

      {/* Chargers Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {chargers.map((ch) => (
          <div key={ch.id} className="bg-white rounded-xl border border-slate-200/80 shadow-sm p-6 flex flex-col justify-between">
            <div>
              <div className="flex items-start justify-between">
                <div>
                  <h3 className="font-bold text-slate-900 text-base">{ch.name}</h3>
                  <p className="text-xs font-mono text-slate-500">{ch.charger_code} • {ch.manufacturer}</p>
                </div>
                {getStatusBadge(ch.status)}
              </div>

              <div className="mt-4 pt-4 border-t border-slate-100 space-y-2 text-xs">
                <div className="flex justify-between">
                  <span className="text-slate-500">Model:</span>
                  <span className="font-medium text-slate-800">{ch.model}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Protocol:</span>
                  <span className="font-mono text-slate-800">{ch.ocpp_protocol}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500">Serial No:</span>
                  <span className="font-mono text-slate-800">{ch.serial_number}</span>
                </div>
              </div>

              {/* Connectors */}
              <div className="mt-4 pt-4 border-t border-slate-100">
                <p className="text-xs font-semibold text-slate-700 uppercase tracking-wider mb-2">Connectors</p>
                <div className="space-y-2">
                  {ch.connectors?.map((conn) => (
                    <div key={conn.id} className="flex items-center justify-between p-2.5 rounded-lg bg-slate-50 border border-slate-100 text-xs">
                      <div className="flex items-center gap-2">
                        <Zap className="w-3.5 h-3.5 text-emerald-600" />
                        <span className="font-semibold text-slate-800">#{conn.connector_index} {conn.connector_type}</span>
                      </div>
                      <div className="flex items-center gap-2">
                        <span className="text-slate-500">{conn.max_power_kw} kW</span>
                        <span className={`w-2 h-2 rounded-full ${conn.status === 'Available' ? 'bg-emerald-500' : 'bg-blue-500'}`}></span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Remote Control Actions */}
            <div className="mt-6 pt-4 border-t border-slate-100 flex gap-2">
              <button 
                disabled={ch.status === 'Charging'} 
                className="flex-1 flex items-center justify-center gap-1.5 py-2 px-3 rounded-lg bg-emerald-600 hover:bg-emerald-700 disabled:opacity-50 text-white text-xs font-medium transition-colors"
              >
                <Play className="w-3.5 h-3.5" />
                <span>Remote Start</span>
              </button>
              <button 
                disabled={ch.status !== 'Charging'} 
                className="flex-1 flex items-center justify-center gap-1.5 py-2 px-3 rounded-lg bg-rose-600 hover:bg-rose-700 disabled:opacity-50 text-white text-xs font-medium transition-colors"
              >
                <Square className="w-3.5 h-3.5" />
                <span>Stop</span>
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
