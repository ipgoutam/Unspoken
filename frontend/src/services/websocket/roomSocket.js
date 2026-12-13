const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000/ws';

export function connectRoomSocket(roomCode, playerId, { onMessage, onOpen, onClose, onError } = {}) {
  const socket = new WebSocket(`${WS_URL}/rooms/${roomCode}/${playerId}`);

  socket.onopen = () => onOpen?.();
  socket.onclose = () => onClose?.();
  socket.onerror = (err) => onError?.(err);
  socket.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data);
      onMessage?.(data);
    } catch {
      // ignore malformed frames
    }
  };

  return {
    send(type, payload = {}) {
      if (socket.readyState === WebSocket.OPEN) {
        socket.send(JSON.stringify({ type, version: 1, payload }));
      }
    },
    close() {
      socket.close();
    },
  };
}
