import { Client } from '@stomp/stompjs';
import SockJS from 'sockjs-client';

class WebSocketService {
  constructor() {
    this.client = null;
    this.subscriptions = new Map();
    this.reconnectAttempts = 0;
    this.maxReconnectAttempts = 5;
  }

  connect(onConnect, onError) {
    if (this.client && this.client.connected) {
      return;
    }

    try {
      // Ensure global is defined (polyfill for sockjs-client)
      if (typeof global === 'undefined') {
        if (typeof window !== 'undefined') {
          window.global = window.global || window;
        }
      }

      const socket = new SockJS('http://localhost:3000/ws');
      this.client = new Client({
        webSocketFactory: () => socket,
        reconnectDelay: 5000,
        heartbeatIncoming: 4000,
        heartbeatOutgoing: 4000,
        onConnect: (frame) => {
          console.log('✅ WebSocket Connected:', frame);
          this.reconnectAttempts = 0;
          if (onConnect) onConnect();
        },
        onStompError: (frame) => {
          console.error('❌ STOMP Error:', frame);
          if (onError) onError(frame);
        },
        onWebSocketClose: () => {
          console.log('🔌 WebSocket Closed');
          this.handleReconnect(onConnect, onError);
        },
      });

      this.client.activate();
    } catch (error) {
      console.warn('WebSocket initialization error (non-critical):', error);
      if (onError) onError(error);
    }
  }

  handleReconnect(onConnect, onError) {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      setTimeout(() => {
        console.log(`🔄 Reconnecting... (Attempt ${this.reconnectAttempts})`);
        this.connect(onConnect, onError);
      }, 5000);
    } else {
      console.error('❌ Max reconnection attempts reached');
    }
  }

  subscribe(topic, callback) {
    if (!this.client || !this.client.connected) {
      console.warn('WebSocket not connected. Cannot subscribe to:', topic);
      return null;
    }

    const subscription = this.client.subscribe(topic, (message) => {
      try {
        const data = JSON.parse(message.body);
        callback(data);
      } catch (error) {
        console.error('Error parsing WebSocket message:', error);
        callback(message.body);
      }
    });

    this.subscriptions.set(topic, subscription);
    console.log('📡 Subscribed to:', topic);
    return subscription;
  }

  unsubscribe(topic) {
    const subscription = this.subscriptions.get(topic);
    if (subscription) {
      subscription.unsubscribe();
      this.subscriptions.delete(topic);
      console.log('🔇 Unsubscribed from:', topic);
    }
  }

  disconnect() {
    if (this.client) {
      // Unsubscribe from all topics
      this.subscriptions.forEach((sub, topic) => {
        this.unsubscribe(topic);
      });

      if (this.client.connected) {
        this.client.deactivate();
      }
      this.client = null;
      console.log('🔌 WebSocket Disconnected');
    }
  }

  isConnected() {
    return this.client && this.client.connected;
  }
}

// Export singleton instance
export const websocketService = new WebSocketService();

export default websocketService;

