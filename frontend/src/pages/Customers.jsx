import React, { useEffect, useState } from 'react';
import { Users, Car, Mail, Phone, Plus } from 'lucide-react';
import { api } from '../services/api';

export default function Customers() {
  const [customers, setCustomers] = useState([
    {
      id: 'cust-1',
      customer_code: 'CUST-A19F82',
      account_balance: '45.00',
      user: {
        full_name: 'Alex Johnson',
        email: 'alex@example.com',
        phone: '+1 555-019-2831'
      },
      vehicles: [
        { id: 'v1', brand: 'Tesla', model: 'Model 3', license_plate: 'EV-8899' }
      ]
    },
    {
      id: 'cust-2',
      customer_code: 'CUST-B88D12',
      account_balance: '120.50',
      user: {
        full_name: 'Sophia Martinez',
        email: 'sophia@example.com',
        phone: '+1 555-044-8822'
      },
      vehicles: [
        { id: 'v2', brand: 'Hyundai', model: 'Ioniq 5', license_plate: 'CA-9921' }
      ]
    }
  ]);

  useEffect(() => {
    async function loadCustomers() {
      try {
        const data = await api.getCustomers();
        if (data && data.length > 0) {
          setCustomers(data);
        }
      } catch (err) {
        console.error("Failed to load customers", err);
      }
    }
    loadCustomers();
  }, []);

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 tracking-tight">Registered Customers</h1>
        <p className="text-sm text-slate-500 mt-1">EV drivers, RFID card credentials, and fleet ownership.</p>
      </div>

      <div className="bg-white rounded-xl border border-slate-200/80 shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-slate-500 text-xs uppercase font-semibold border-b border-slate-200">
              <tr>
                <th className="px-6 py-3.5">Customer Name</th>
                <th className="px-6 py-3.5">Customer Code</th>
                <th className="px-6 py-3.5">Contact Info</th>
                <th className="px-6 py-3.5">Registered Vehicles</th>
                <th className="px-6 py-3.5">Account Balance</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {customers.map((c) => (
                <tr key={c.id} className="hover:bg-slate-50/70 transition-colors">
                  <td className="px-6 py-4 font-semibold text-slate-900">
                    {c.user?.full_name || 'N/A'}
                  </td>
                  <td className="px-6 py-4 font-mono text-xs text-slate-600">
                    {c.customer_code}
                  </td>
                  <td className="px-6 py-4 text-xs text-slate-600 space-y-1">
                    <div className="flex items-center gap-1.5">
                      <Mail className="w-3.5 h-3.5 text-slate-400" />
                      <span>{c.user?.email}</span>
                    </div>
                    {c.user?.phone && (
                      <div className="flex items-center gap-1.5">
                        <Phone className="w-3.5 h-3.5 text-slate-400" />
                        <span>{c.user?.phone}</span>
                      </div>
                    )}
                  </td>
                  <td className="px-6 py-4 text-xs">
                    {c.vehicles?.map((v) => (
                      <span key={v.id} className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-slate-100 text-slate-700 mr-1.5 font-medium">
                        <Car className="w-3 h-3 text-slate-400" />
                        {v.brand} {v.model} ({v.license_plate})
                      </span>
                    ))}
                  </td>
                  <td className="px-6 py-4 font-semibold text-slate-900">
                    ${parseFloat(c.account_balance).toFixed(2)}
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
