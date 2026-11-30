import React, { useEffect, useState } from 'react';
import { MapPin, Plus, Search, Filter, Zap, MoreVertical, Edit2, Trash2 } from 'lucide-react';
import { api } from '../services/api';

export default function Stations() {
  const [stations, setStations] = useState([
    {
      id: '1',
      station_code: 'STN-001',
      name: 'Downtown Supercharger Hub',
      address: '100 Main St, Metropolis',
      latitude: '37.7749',
      longitude: '-122.4194',
      max_power_kw: '350.00',
      status: 'ACTIVE',
      chargers: [
        { id: 'c1', charger_code: 'CP-001', status: 'Available' },
        { id: 'c2', charger_code: 'CP-002', status: 'Charging' }
      ]
    },
    {
      id: '2',
      station_code: 'STN-002',
      name: 'Westside Highway Rest Stop',
      address: '500 Interstate 10, West District',
      latitude: '37.8044',
      longitude: '-122.2711',
      max_power_kw: '240.00',
      status: 'ACTIVE',
      chargers: [
        { id: 'c3', charger_code: 'CP-003', status: 'Available' }
      ]
    }
  ]);
  const [searchTerm, setSearchTerm] = useState('');
  const [showModal, setShowModal] = useState(false);
  const [newStation, setNewStation] = useState({
    station_code: '',
    name: '',
    address: '',
    latitude: '37.774929',
    longitude: '-122.419416',
    max_power_kw: '150.00',
    status: 'ACTIVE'
  });

  useEffect(() => {
    async function loadStations() {
      try {
        const data = await api.getStations();
        if (data && data.length > 0) {
          setStations(data);
        }
      } catch (err) {
        console.error("Failed to load stations", err);
      }
    }
    loadStations();
  }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      const created = await api.createStation(newStation);
      setStations([...stations, created]);
      setShowModal(false);
      setNewStation({
        station_code: '',
        name: '',
        address: '',
        latitude: '37.774929',
        longitude: '-122.419416',
        max_power_kw: '150.00',
        status: 'ACTIVE'
      });
    } catch (err) {
      alert(err.message || 'Error creating station');
    }
  };

  const filteredStations = stations.filter(s => 
    s.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    s.station_code.toLowerCase().includes(searchTerm.toLowerCase()) ||
    s.address.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 tracking-tight">Charging Stations</h1>
          <p className="text-sm text-slate-500 mt-1">Manage physical locations, power capacity, and site infrastructure.</p>
        </div>
        <button
          onClick={() => setShowModal(true)}
          className="inline-flex items-center gap-2 px-4 py-2 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg text-sm font-medium transition-colors shadow-sm"
        >
          <Plus className="w-4 h-4" />
          <span>Add New Station</span>
        </button>
      </div>

      {/* Filters & Search */}
      <div className="bg-white p-4 rounded-xl border border-slate-200/80 shadow-sm flex flex-col sm:flex-row gap-4 justify-between items-center">
        <div className="relative w-full sm:w-96">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
          <input
            type="text"
            placeholder="Search stations by name, code or address..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full pl-9 pr-4 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
          />
        </div>
        <div className="flex items-center gap-2 self-end sm:self-auto text-xs text-slate-500 font-medium">
          Showing {filteredStations.length} locations
        </div>
      </div>

      {/* Stations Table */}
      <div className="bg-white rounded-xl border border-slate-200/80 shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-slate-500 text-xs uppercase font-semibold border-b border-slate-200">
              <tr>
                <th className="px-6 py-3.5">Station Details</th>
                <th className="px-6 py-3.5">Station Code</th>
                <th className="px-6 py-3.5">Max Power</th>
                <th className="px-6 py-3.5">Chargers</th>
                <th className="px-6 py-3.5">Status</th>
                <th className="px-6 py-3.5 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {filteredStations.map((station) => (
                <tr key={station.id} className="hover:bg-slate-50/70 transition-colors">
                  <td className="px-6 py-4">
                    <div className="font-semibold text-slate-900">{station.name}</div>
                    <div className="text-xs text-slate-500 flex items-center gap-1 mt-0.5">
                      <MapPin className="w-3 h-3 text-slate-400 shrink-0" />
                      {station.address}
                    </div>
                  </td>
                  <td className="px-6 py-4 font-mono text-xs text-slate-600 font-medium">
                    {station.station_code}
                  </td>
                  <td className="px-6 py-4 font-medium text-slate-900">
                    {station.max_power_kw} kW
                  </td>
                  <td className="px-6 py-4">
                    <div className="flex items-center gap-1.5 text-xs text-slate-700 font-medium">
                      <Zap className="w-3.5 h-3.5 text-emerald-600" />
                      {station.chargers?.length || 0} Installed
                    </div>
                  </td>
                  <td className="px-6 py-4">
                    <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-emerald-100 text-emerald-800">
                      {station.status}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-right">
                    <div className="flex items-center justify-end gap-2">
                      <button className="p-1.5 text-slate-400 hover:text-slate-700 rounded-md hover:bg-slate-100">
                        <Edit2 className="w-4 h-4" />
                      </button>
                      <button className="p-1.5 text-slate-400 hover:text-red-600 rounded-md hover:bg-red-50">
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Modal: Add Station */}
      {showModal && (
        <div className="fixed inset-0 bg-slate-950/40 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-xl shadow-xl border border-slate-200 max-w-lg w-full p-6">
            <h3 className="text-lg font-bold text-slate-900 mb-4">Add New Charging Station</h3>
            <form onSubmit={handleCreate} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-slate-700 uppercase mb-1">Station Code</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. STN-DOWNTOWN-01"
                  value={newStation.station_code}
                  onChange={(e) => setNewStation({ ...newStation, station_code: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 uppercase mb-1">Station Name</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Metro Supercharger Hub"
                  value={newStation.name}
                  onChange={(e) => setNewStation({ ...newStation, name: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 uppercase mb-1">Physical Address</label>
                <input
                  type="text"
                  required
                  placeholder="Street, City, State"
                  value={newStation.address}
                  onChange={(e) => setNewStation({ ...newStation, address: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 uppercase mb-1">Latitude</label>
                  <input
                    type="text"
                    value={newStation.latitude}
                    onChange={(e) => setNewStation({ ...newStation, latitude: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 uppercase mb-1">Longitude</label>
                  <input
                    type="text"
                    value={newStation.longitude}
                    onChange={(e) => setNewStation({ ...newStation, longitude: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  />
                </div>
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 uppercase mb-1">Max Power (kW)</label>
                <input
                  type="number"
                  value={newStation.max_power_kw}
                  onChange={(e) => setNewStation({ ...newStation, max_power_kw: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>

              <div className="flex justify-end gap-3 pt-4 border-t border-slate-100">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="px-4 py-2 text-sm font-medium text-slate-600 hover:bg-slate-100 rounded-lg"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 text-sm font-medium bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg"
                >
                  Create Station
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
