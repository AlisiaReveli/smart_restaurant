export default function UserBar({ userId, sessionId, onChangeUser }) {
  return (
    <div className="user-bar">
      <label>
        User ID:
        <input
          type="text"
          value={userId}
          onChange={(e) => onChangeUser(e.target.value)}
        />
      </label>
      <span className="session-badge">Session: {sessionId.slice(0, 8)}</span>
    </div>
  );
}
