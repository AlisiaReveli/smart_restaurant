import { useState, useMemo } from "react";
import ChatWindow from "./components/ChatWindow";
import { sendMessage } from "./services/api";
import "./App.css";

const DEFAULT_USER = "sarah_123";

function generateSessionId() {
  return crypto.randomUUID();
}

export default function App() {
  const userId = DEFAULT_USER;
  const sessionId = useMemo(generateSessionId, []);
  const [messages, setMessages] = useState([]);
  const [chatLoading, setChatLoading] = useState(false);

  const handleSend = async (text) => {
    setMessages((prev) => [...prev, { role: "user", content: text }]);
    setChatLoading(true);

    try {
      const data = await sendMessage(userId, sessionId, text);
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: data.reply },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: `Error: ${err.message}` },
      ]);
    } finally {
      setChatLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <img src="/header-bg.png" alt="Charls" className="header-image" />
      </header>
      <div className="app-body">
        <ChatWindow
          messages={messages}
          onSend={handleSend}
          loading={chatLoading}
        />
      </div>
    </div>
  );
}
