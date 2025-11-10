import React, { useState } from 'react';
import axios from '../api/axios';
import { CreditCard, CheckCircle, XCircle } from 'lucide-react';

const Payments = () => {
  const [reference, setReference] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const verifyPayment = async () => {
    if (!reference.trim()) {
      alert('Please enter a payment reference');
      return;
    }

    setLoading(true);
    setResult(null);

    try {
      const response = await axios.post('/payments/verify', { reference });
      setResult({ success: true, data: response.data });
    } catch (error) {
      setResult({ 
        success: false, 
        error: error.response?.data?.detail || error.message 
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold text-gray-900">Payment Verification</h1>

      <div className="bg-white rounded-lg shadow-sm border p-6 max-w-2xl">
        <div className="flex items-start space-x-4 mb-6">
          <div className="bg-blue-100 p-3 rounded-lg">
            <CreditCard className="text-blue-600" size={24} />
          </div>
          <div>
            <h2 className="text-xl font-bold text-gray-900 mb-2">Verify Paystack Payment</h2>
            <p className="text-gray-600">Enter the Paystack reference to verify and update payment status</p>
          </div>
        </div>

        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Payment Reference</label>
            <input
              type="text"
              value={reference}
              onChange={(e) => setReference(e.target.value)}
              placeholder="Enter Paystack reference (e.g., T123456789)"
              className="w-full border border-gray-300 rounded-lg px-4 py-3 focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <button
            onClick={verifyPayment}
            disabled={loading}
            className="w-full bg-blue-600 text-white px-4 py-3 rounded-lg hover:bg-blue-700 disabled:bg-blue-400 font-semibold"
          >
            {loading ? 'Verifying...' : 'Verify Payment'}
          </button>
        </div>
      </div>

      {result && (
        <div className={`bg-white rounded-lg shadow-sm border p-6 max-w-2xl ${
          result.success ? 'border-green-200' : 'border-red-200'
        }`}>
          <div className="flex items-start space-x-4">
            <div className={`p-3 rounded-lg ${
              result.success ? 'bg-green-100' : 'bg-red-100'
            }`}>
              {result.success ? (
                <CheckCircle className="text-green-600" size={32} />
              ) : (
                <XCircle className="text-red-600" size={32} />
              )}
            </div>
            <div className="flex-1">
              <h3 className="text-xl font-bold mb-2">
                {result.success ? 'Verification Successful' : 'Verification Failed'}
              </h3>
              {result.success ? (
                <div className="space-y-2">
                  <p className="text-gray-700">{result.data.message}</p>
                  {result.data.type && (
                    <p className="text-sm text-gray-600">
                      Type: <span className="font-semibold">{result.data.type}</span>
                    </p>
                  )}
                  <div className="mt-4 p-4 bg-green-50 rounded-lg">
                    <p className="text-sm font-semibold text-green-800">✓ Payment status has been updated in the database</p>
                  </div>
                </div>
              ) : (
                <div className="space-y-2">
                  <p className="text-red-700">{result.error}</p>
                  <p className="text-sm text-gray-600">Please check the reference and try again.</p>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      <div className="bg-blue-50 border border-blue-200 rounded-lg p-6 max-w-2xl">
        <h3 className="font-semibold text-blue-900 mb-2">How to use:</h3>
        <ul className="list-disc list-inside space-y-1 text-blue-800 text-sm">
          <li>Get the Paystack payment reference from your Paystack dashboard</li>
          <li>Enter it in the field above and click 'Verify Payment'</li>
          <li>The system will verify the payment with Paystack</li>
          <li>If successful, the corresponding registration will be marked as paid</li>
          <li>Works for conference registrations, MoreLife sessions, and ebook purchases</li>
        </ul>
      </div>
    </div>
  );
};

export default Payments;