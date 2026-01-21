import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { useAuthStore } from '@/store/authStore';
import { useBookingStore } from '@/store/bookingStore';
import { bookingService } from '@/services/bookingService';
import { chatService } from '@/services/chatService';
import { authService } from '@/services/authService';
import { formatDateTime } from '@/utils/helpers';
import { Button } from './Button';

export const Sidebar: React.FC = () => {
  const navigate = useNavigate();
  const { user, logout } = useAuthStore();
  const {
    resetBooking,
    selectedChatSession,
    setSelectedChatSession,
  } = useBookingStore();

  const { data: bookings = [] } = useQuery({
    queryKey: ['my-bookings'],
    queryFn: bookingService.getMyBookings,
  });
  const { data: chatHistory = [] } = useQuery({
    queryKey: ['recent-chats'],
    queryFn: chatService.getHistory,
  });

  const completedTrips = bookings.filter(b => b.status === 'completed').length;

  const handleNewTrip = () => {
    resetBooking();
  };

  const handleSignOut = async () => {
    try {
      await authService.logout();
    } catch (error) {
      console.error('Logout failed', error);
    }
    logout();
    navigate('/login');
  };

  return (
    <div className="w-80 bg-gradient-to-b from-primary-600 to-primary-800 text-white h-screen flex flex-col">
      {/* Header */}
      <div className="p-6 border-b border-primary-500">
        <h1 className="text-2xl font-bold flex items-center gap-2">
          🚗 Ride Booking Agent
        </h1>
      </div>

      {/* User Profile */}
      {user && (
        <div className="p-6 bg-primary-700 bg-opacity-50">
          <div className="flex items-center gap-3 mb-4">
            <div className="w-12 h-12 bg-primary-400 rounded-full flex items-center justify-center text-xl font-bold">
              {user.name.charAt(0).toUpperCase()}
            </div>
            <div className="flex-1 overflow-hidden">
              <h3 className="font-semibold text-lg truncate">{user.name}</h3>
              <p className="text-sm text-primary-200 truncate">{user.email}</p>
            </div>
          </div>
          <p className="text-sm text-primary-200">📞 {user.phone}</p>
        </div>
      )}

      {/* Stats */}
      <div className="p-6 space-y-3">
        <div className="bg-primary-700 bg-opacity-50 rounded-lg p-4">
          <div className="text-2xl font-bold">{bookings.length}</div>
          <div className="text-sm text-primary-200">Total Bookings</div>
        </div>
        <div className="bg-primary-700 bg-opacity-50 rounded-lg p-4">
          <div className="text-2xl font-bold">{completedTrips}</div>
          <div className="text-sm text-primary-200">Completed Trips</div>
        </div>
      </div>

      {/* Actions */}
      <div className="px-6 mb-6 space-y-3">
        <Button
          onClick={handleNewTrip}
          className="w-full"
        >
          ✨ Start New Trip
        </Button>
        <Button
          onClick={handleSignOut}
          variant="outline"
          className="w-full border-white/60 text-white hover:border-white hover:text-white"
        >
          Sign out
        </Button>
      </div>

      <div className="px-6 space-y-4 flex-1 overflow-y-auto">
        <div>
          <div className="text-sm font-semibold text-primary-200 mb-3">
            Recent chats
          </div>
          {chatHistory.length === 0 ? (
            <p className="text-xs text-primary-200">
              Your latest chat sessions will appear here.
            </p>
          ) : (
            <div className="space-y-2">
              {chatHistory.map(history => {
                const isActive = selectedChatSession?.session_id === history.session_id;
                return (
                  <button
                    key={history.history_id}
                    className={`w-full text-left rounded-xl px-4 py-3 border text-sm transition ${
                      isActive
                        ? 'border-white bg-white text-primary-700 shadow-lg'
                        : 'border-transparent bg-white/10 text-white hover:bg-white/20'
                    }`}
                    onClick={() => setSelectedChatSession(history)}
                  >
                    <div className="font-semibold">
                      {history.summary || 'Chat session'}
                    </div>
                    <p className="text-xs text-primary-200 mt-1 truncate">
                      {history.last_message || 'Chat history'}
                    </p>
                    <div className="text-xs text-primary-300 mt-1">
                      {formatDateTime(history.created_at)}
                    </div>
                  </button>
                );
              })}
            </div>
          )}
        </div>

        <div>
          <div className="text-sm font-semibold text-primary-200 mb-2">NAVIGATION</div>
          <p className="text-xs text-primary-200">
            Continue chatting or book another ride from the main panel.
          </p>
        </div>
      </div>

      {/* Footer */}
      <div className="p-6 border-t border-primary-500 text-sm">
        <div className="space-y-2 text-primary-200">
          <div>✓ Real-time booking</div>
          <div>✓ Multiple vehicle types</div>
          <div>✓ AI-powered agent</div>
          <div className="pt-3 text-xs">v1.0.0</div>
        </div>
      </div>
    </div>
  );
};
