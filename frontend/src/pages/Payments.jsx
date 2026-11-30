import React, { useEffect, useState } from 'react';
import { CreditCard, CheckCircle, Clock, FileText, ArrowUpRight } from 'lucide-react';
import { api } from '../services/api';

export default function Payments() {
  const [invoices, setInvoices] = useState([
    {
      id: 'inv-1',
      invoice_number: 'INV-A92B3C',
      total_amount: '18.45',
      tax_amount: '1.20',
      status: 'PAID',
      created_at: new Date(Date.now() - 2 * 3600 * 1000).toISOString()
    },
    {
      id: 'inv-2',
      invoice_number: 'INV-D88E1F',
      total_amount: '24.10',
      tax_amount: '1.57',
      status: 'UNPAID',
      created_at: new Date(Date.now() - 30 * 60 * 1000).toISOString()
    }
  ]);

  useEffect(() => {
    async function loadInvoices() {
      try {
        const data = await api.getInvoices();
        if (data && data.length > 0) {
          setInvoices(data);
        }
      } catch (err) {
        console.error("Failed to load invoices", err);
      }
    }
    loadInvoices();
  }, []);

  const handlePay = async (invoiceId) => {
    try {
      await api.payInvoice({ invoice_id: invoiceId, payment_method: 'SIMULATED_CARD' });
      alert('Payment processed successfully!');
      const updated = await api.getInvoices();
      setInvoices(updated);
    } catch (err) {
      alert(err.message || 'Payment error');
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 tracking-tight">Billing & Invoices</h1>
        <p className="text-sm text-slate-500 mt-1">Payment transactions, automated session invoices, and tariff calculations.</p>
      </div>

      <div className="bg-white rounded-xl border border-slate-200/80 shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-slate-500 text-xs uppercase font-semibold border-b border-slate-200">
              <tr>
                <th className="px-6 py-3.5">Invoice #</th>
                <th className="px-6 py-3.5">Date</th>
                <th className="px-6 py-3.5">Tax (7%)</th>
                <th className="px-6 py-3.5">Total Amount</th>
                <th className="px-6 py-3.5">Status</th>
                <th className="px-6 py-3.5 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {invoices.map((inv) => (
                <tr key={inv.id} className="hover:bg-slate-50/70 transition-colors">
                  <td className="px-6 py-4 font-mono font-medium text-slate-900 text-xs">
                    {inv.invoice_number}
                  </td>
                  <td className="px-6 py-4 text-xs text-slate-600">
                    {new Date(inv.created_at).toLocaleString()}
                  </td>
                  <td className="px-6 py-4 text-xs text-slate-500">
                    ${parseFloat(inv.tax_amount).toFixed(2)}
                  </td>
                  <td className="px-6 py-4 font-semibold text-slate-900">
                    ${parseFloat(inv.total_amount).toFixed(2)}
                  </td>
                  <td className="px-6 py-4">
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                      inv.status === 'PAID' 
                        ? 'bg-emerald-100 text-emerald-800' 
                        : 'bg-amber-100 text-amber-800'
                    }`}>
                      {inv.status}
                    </span>
                  </td>
                  <td className="px-6 py-4 text-right">
                    {inv.status === 'UNPAID' && (
                      <button
                        onClick={() => handlePay(inv.id)}
                        className="inline-flex items-center gap-1.5 px-3 py-1 bg-emerald-600 hover:bg-emerald-700 text-white rounded-md text-xs font-medium transition-colors"
                      >
                        <CreditCard className="w-3.5 h-3.5" />
                        <span>Pay Now</span>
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
