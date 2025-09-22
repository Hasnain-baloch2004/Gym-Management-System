import React, { useState, useEffect } from "react";
import "./App.css";
import axios from "axios";
import { format, parseISO } from "date-fns";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Components
const LoadingSpinner = () => (
  <div className="flex items-center justify-center py-8">
    <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
  </div>
);

const Dashboard = ({ stats }) => (
  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
    <div className="bg-gradient-to-r from-blue-500 to-blue-600 text-white p-6 rounded-xl shadow-lg animate-fadeIn">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-blue-100">Total Clients</p>
          <p className="text-3xl font-bold">{stats.total_clients}</p>
        </div>
        <div className="bg-white bg-opacity-20 p-3 rounded-lg">
          <svg className="w-8 h-8" fill="currentColor" viewBox="0 0 20 20">
            <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path>
          </svg>
        </div>
      </div>
    </div>
    
    <div className="bg-gradient-to-r from-green-500 to-green-600 text-white p-6 rounded-xl shadow-lg animate-fadeIn">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-green-100">Active Clients</p>
          <p className="text-3xl font-bold">{stats.active_clients}</p>
        </div>
        <div className="bg-white bg-opacity-20 p-3 rounded-lg">
          <svg className="w-8 h-8" fill="currentColor" viewBox="0 0 20 20">
            <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path>
          </svg>
        </div>
      </div>
    </div>
    
    <div className="bg-gradient-to-r from-yellow-500 to-yellow-600 text-white p-6 rounded-xl shadow-lg animate-fadeIn">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-yellow-100">Due Payments</p>
          <p className="text-3xl font-bold">{stats.due_clients}</p>
        </div>
        <div className="bg-white bg-opacity-20 p-3 rounded-lg">
          <svg className="w-8 h-8" fill="currentColor" viewBox="0 0 20 20">
            <path d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"></path>
          </svg>
        </div>
      </div>
    </div>
    
    <div className="bg-gradient-to-r from-red-500 to-red-600 text-white p-6 rounded-xl shadow-lg animate-fadeIn">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-red-100">Inactive</p>
          <p className="text-3xl font-bold">{stats.inactive_clients}</p>
        </div>
        <div className="bg-white bg-opacity-20 p-3 rounded-lg">
          <svg className="w-8 h-8" fill="currentColor" viewBox="0 0 20 20">
            <path d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"></path>
          </svg>
        </div>
      </div>
    </div>
  </div>
);

const ClientCard = ({ client, onRecordPayment, onViewDetails }) => {
  const getStatusColor = (status) => {
    switch (status) {
      case 'active': return 'bg-green-100 text-green-800 border-green-200';
      case 'due': return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      case 'inactive': return 'bg-red-100 text-red-800 border-red-200';
      default: return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  return (
    <div className="bg-white rounded-xl shadow-lg p-6 hover:shadow-xl transition-all duration-300 border border-gray-100 hover:scale-105 animate-slideIn">
      <div className="flex justify-between items-start mb-4">
        <div>
          <h3 className="text-xl font-bold text-gray-800">{client.full_name}</h3>
          <p className="text-gray-600">{client.phone}</p>
        </div>
        <span className={`px-3 py-1 rounded-full text-sm font-medium border ${getStatusColor(client.status)}`}>
          {client.status.charAt(0).toUpperCase() + client.status.slice(1)}
        </span>
      </div>
      
      <div className="space-y-2 mb-4">
        <div className="flex justify-between">
          <span className="text-gray-600">Monthly Fee:</span>
          <span className="font-semibold">₹{client.monthly_fee}</span>
        </div>
        <div className="flex justify-between">
          <span className="text-gray-600">Joined:</span>
          <span className="text-sm">{format(parseISO(client.join_date), 'MMM dd, yyyy')}</span>
        </div>
        {client.last_payment_month && (
          <div className="flex justify-between">
            <span className="text-gray-600">Last Payment:</span>
            <span className="text-sm">{client.last_payment_month}</span>
          </div>
        )}
        {client.months_due > 0 && (
          <div className="flex justify-between">
            <span className="text-gray-600">Months Due:</span>
            <span className="text-red-600 font-semibold">{client.months_due}</span>
          </div>
        )}
      </div>
      
      <div className="flex space-x-2">
        <button
          onClick={() => onRecordPayment(client)}
          className="flex-1 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition duration-200 text-sm font-medium"
        >
          Record Payment
        </button>
        <button
          onClick={() => onViewDetails(client)}
          className="px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition duration-200 text-sm font-medium"
        >
          Details
        </button>
      </div>
    </div>
  );
};

const ClientForm = ({ onSubmit, onCancel, client = null }) => {
  const [formData, setFormData] = useState({
    full_name: client?.full_name || '',
    phone: client?.phone || '',
    join_date: client?.join_date || new Date().toISOString().split('T')[0],
    monthly_fee: client?.monthly_fee || ''
  });

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit(formData);
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 animate-fadeIn">
      <div className="bg-white rounded-xl p-8 max-w-md w-full mx-4 animate-slideIn">
        <h2 className="text-2xl font-bold text-gray-800 mb-6">
          {client ? 'Edit Client' : 'Add New Client'}
        </h2>
        
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Full Name</label>
            <input
              type="text"
              required
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200"
              value={formData.full_name}
              onChange={(e) => setFormData({...formData, full_name: e.target.value})}
              placeholder="Enter full name"
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Phone Number</label>
            <input
              type="tel"
              required
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200"
              value={formData.phone}
              onChange={(e) => setFormData({...formData, phone: e.target.value})}
              placeholder="Enter phone number"
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Join Date</label>
            <input
              type="date"
              required
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200"
              value={formData.join_date}
              onChange={(e) => setFormData({...formData, join_date: e.target.value})}
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Monthly Fee (₹)</label>
            <input
              type="number"
              required
              min="0"
              step="0.01"
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200"
              value={formData.monthly_fee}
              onChange={(e) => setFormData({...formData, monthly_fee: e.target.value})}
              placeholder="Enter monthly fee"
            />
          </div>
          
          <div className="flex space-x-4 pt-4">
            <button
              type="submit"
              className="flex-1 bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 transition duration-200 font-medium"
            >
              {client ? 'Update Client' : 'Add Client'}
            </button>
            <button
              type="button"
              onClick={onCancel}
              className="flex-1 border border-gray-300 text-gray-700 py-3 rounded-lg hover:bg-gray-50 transition duration-200 font-medium"
            >
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

const PaymentForm = ({ client, onSubmit, onCancel }) => {
  const currentDate = new Date();
  const [formData, setFormData] = useState({
    year: currentDate.getFullYear(),
    month: currentDate.getMonth() + 1,
    amount_paid: client?.monthly_fee || '',
    payment_date: new Date().toISOString().split('T')[0]
  });

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit({
      ...formData,
      client_id: client.id
    });
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 animate-fadeIn">
      <div className="bg-white rounded-xl p-8 max-w-md w-full mx-4 animate-slideIn">
        <h2 className="text-2xl font-bold text-gray-800 mb-6">Record Payment</h2>
        <p className="text-gray-600 mb-6">Recording payment for: <strong>{client.full_name}</strong></p>
        
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Year</label>
              <input
                type="number"
                required
                min="2020"
                max="2030"
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200"
                value={formData.year}
                onChange={(e) => setFormData({...formData, year: parseInt(e.target.value)})}
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Month</label>
              <select
                required
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200"
                value={formData.month}
                onChange={(e) => setFormData({...formData, month: parseInt(e.target.value)})}
              >
                {Array.from({length: 12}, (_, i) => (
                  <option key={i+1} value={i+1}>
                    {new Date(2024, i).toLocaleString('default', { month: 'long' })}
                  </option>
                ))}
              </select>
            </div>
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Amount Paid (₹)</label>
            <input
              type="number"
              required
              min="0"
              step="0.01"
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200"
              value={formData.amount_paid}
              onChange={(e) => setFormData({...formData, amount_paid: e.target.value})}
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Payment Date</label>
            <input
              type="date"
              required
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200"
              value={formData.payment_date}
              onChange={(e) => setFormData({...formData, payment_date: e.target.value})}
            />
          </div>
          
          <div className="flex space-x-4 pt-4">
            <button
              type="submit"
              className="flex-1 bg-green-600 text-white py-3 rounded-lg hover:bg-green-700 transition duration-200 font-medium"
            >
              Record Payment
            </button>
            <button
              type="button"
              onClick={onCancel}
              className="flex-1 border border-gray-300 text-gray-700 py-3 rounded-lg hover:bg-gray-50 transition duration-200 font-medium"
            >
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [clients, setClients] = useState([]);
  const [stats, setStats] = useState({
    total_clients: 0,
    active_clients: 0,
    due_clients: 0,
    inactive_clients: 0,
    monthly_revenue: 0,
    total_revenue: 0
  });
  const [loading, setLoading] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [showClientForm, setShowClientForm] = useState(false);
  const [showPaymentForm, setShowPaymentForm] = useState(false);
  const [selectedClient, setSelectedClient] = useState(null);
  const [notification, setNotification] = useState('');

  const showNotification = (message) => {
    setNotification(message);
    setTimeout(() => setNotification(''), 3000);
  };

  const fetchStats = async () => {
    try {
      const response = await axios.get(`${API}/dashboard`);
      setStats(response.data);
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  };

  const fetchClients = async (status = 'all', search = '') => {
    setLoading(true);
    try {
      const response = await axios.get(`${API}/clients`, {
        params: { status, search }
      });
      setClients(response.data);
    } catch (error) {
      console.error('Error fetching clients:', error);
      showNotification('Error loading clients');
    } finally {
      setLoading(false);
    }
  };

  const handleCreateClient = async (clientData) => {
    try {
      await axios.post(`${API}/clients`, clientData);
      setShowClientForm(false);
      fetchClients();
      fetchStats();
      showNotification('Client added successfully!');
    } catch (error) {
      console.error('Error creating client:', error);
      showNotification('Error adding client. Phone number may already exist.');
    }
  };

  const handleRecordPayment = async (paymentData) => {
    try {
      await axios.post(`${API}/payments`, paymentData);
      setShowPaymentForm(false);
      setSelectedClient(null);
      fetchClients();
      fetchStats();
      showNotification('Payment recorded successfully!');
    } catch (error) {
      console.error('Error recording payment:', error);
      showNotification('Error recording payment. Payment may already exist for this month.');
    }
  };

  useEffect(() => {
    fetchStats();
    fetchClients();
  }, []);

  useEffect(() => {
    const statusMap = {
      'dashboard': 'all',
      'all': 'all',
      'active': 'active',
      'due': 'due',
      'inactive': 'inactive'
    };
    
    if (activeTab !== 'dashboard') {
      fetchClients(statusMap[activeTab], searchTerm);
    }
  }, [activeTab, searchTerm]);

  const getTabCount = (tab) => {
    switch (tab) {
      case 'active': return stats.active_clients;
      case 'due': return stats.due_clients;
      case 'inactive': return stats.inactive_clients;
      default: return stats.total_clients;
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-lg border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div className="flex items-center space-x-4">
              <div className="bg-blue-600 p-3 rounded-xl">
                <svg className="w-8 h-8 text-white" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M3 4a1 1 0 011-1h12a1 1 0 011 1v2a1 1 0 01-1 1H4a1 1 0 01-1-1V4zM3 10a1 1 0 011-1h6a1 1 0 011 1v6a1 1 0 01-1 1H4a1 1 0 01-1-1v-6zM14 9a1 1 0 00-1 1v6a1 1 0 001 1h2a1 1 0 001-1v-6a1 1 0 00-1-1h-2z"></path>
                </svg>
              </div>
              <div>
                <h1 className="text-3xl font-bold text-gray-800">Gym Manager</h1>
                <p className="text-gray-600">Client & Payment Management System</p>
              </div>
            </div>
            <div className="text-right">
              <p className="text-sm text-gray-600">Monthly Revenue</p>
              <p className="text-2xl font-bold text-green-600">₹{stats.monthly_revenue}</p>
            </div>
          </div>
        </div>
      </header>

      {/* Navigation */}
      <nav className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex space-x-8 overflow-x-auto">
            {[
              { id: 'dashboard', label: 'Dashboard', icon: '📊' },
              { id: 'all', label: 'All Clients', icon: '👥' },
              { id: 'active', label: 'Active', icon: '✅' },
              { id: 'due', label: 'Due', icon: '⏰' },
              { id: 'inactive', label: 'Inactive', icon: '❌' }
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center space-x-2 py-4 px-6 border-b-2 font-medium text-sm transition-colors duration-200 ${
                  activeTab === tab.id
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                <span>{tab.icon}</span>
                <span>{tab.label}</span>
                {tab.id !== 'dashboard' && (
                  <span className="bg-gray-100 text-gray-600 px-2 py-1 rounded-full text-xs">
                    {getTabCount(tab.id)}
                  </span>
                )}
              </button>
            ))}
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Dashboard View */}
        {activeTab === 'dashboard' && (
          <div className="animate-fadeIn">
            <Dashboard stats={stats} />
            <div className="bg-white rounded-xl shadow-lg p-6">
              <h2 className="text-2xl font-bold text-gray-800 mb-6">Quick Actions</h2>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <button
                  onClick={() => setShowClientForm(true)}
                  className="bg-blue-600 text-white p-6 rounded-xl hover:bg-blue-700 transition duration-200 text-center"
                >
                  <div className="text-3xl mb-2">👤</div>
                  <div className="font-semibold">Add New Client</div>
                </button>
                <button
                  onClick={() => setActiveTab('due')}
                  className="bg-yellow-600 text-white p-6 rounded-xl hover:bg-yellow-700 transition duration-200 text-center"
                >
                  <div className="text-3xl mb-2">💰</div>
                  <div className="font-semibold">Collect Due Payments</div>
                </button>
                <button
                  onClick={() => setActiveTab('all')}
                  className="bg-green-600 text-white p-6 rounded-xl hover:bg-green-700 transition duration-200 text-center"
                >
                  <div className="text-3xl mb-2">📋</div>
                  <div className="font-semibold">View All Clients</div>
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Client Lists */}
        {activeTab !== 'dashboard' && (
          <div className="animate-fadeIn">
            {/* Search and Add Client */}
            <div className="bg-white rounded-xl shadow-lg p-6 mb-8">
              <div className="flex flex-col md:flex-row md:items-center md:justify-between space-y-4 md:space-y-0">
                <div className="flex-1 max-w-md">
                  <div className="relative">
                    <input
                      type="text"
                      placeholder="Search by name or phone..."
                      className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition duration-200"
                      value={searchTerm}
                      onChange={(e) => setSearchTerm(e.target.value)}
                    />
                    <svg className="absolute left-3 top-3.5 h-5 w-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"></path>
                    </svg>
                  </div>
                </div>
                <button
                  onClick={() => setShowClientForm(true)}
                  className="bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 transition duration-200 font-medium flex items-center space-x-2"
                >
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 6v6m0 0v6m0-6h6m-6 0H6"></path>
                  </svg>
                  <span>Add Client</span>
                </button>
              </div>
            </div>

            {/* Client Grid */}
            {loading ? (
              <LoadingSpinner />
            ) : clients.length === 0 ? (
              <div className="text-center py-12">
                <div className="text-6xl mb-4">🏃‍♂️</div>
                <h3 className="text-xl font-semibold text-gray-800 mb-2">No clients found</h3>
                <p className="text-gray-600">
                  {searchTerm ? 'Try adjusting your search terms' : 'Add your first client to get started'}
                </p>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {clients.map((client) => (
                  <ClientCard
                    key={client.id}
                    client={client}
                    onRecordPayment={(client) => {
                      setSelectedClient(client);
                      setShowPaymentForm(true);
                    }}
                    onViewDetails={(client) => {
                      setSelectedClient(client);
                      // Could add a details modal here
                    }}
                  />
                ))}
              </div>
            )}
          </div>
        )}
      </main>

      {/* Modals */}
      {showClientForm && (
        <ClientForm
          onSubmit={handleCreateClient}
          onCancel={() => setShowClientForm(false)}
        />
      )}

      {showPaymentForm && selectedClient && (
        <PaymentForm
          client={selectedClient}
          onSubmit={handleRecordPayment}
          onCancel={() => {
            setShowPaymentForm(false);
            setSelectedClient(null);
          }}
        />
      )}

      {/* Notification */}
      {notification && (
        <div className="fixed bottom-4 right-4 bg-green-600 text-white px-6 py-3 rounded-lg shadow-lg animate-slideIn z-50">
          {notification}
        </div>
      )}
    </div>
  );
}

export default App;