import React, { useState } from "react";
import { createRoot } from "react-dom/client";
import { Search, Sparkles, Trophy } from "lucide-react";
import "./styles.css";

const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000";

function App() {
  const [queryType, setQueryType] = useState("friend_code");
  const [identifier, setIdentifier] = useState("");
  const [target, setTarget] = useState("冲分");
  const [data, setData] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function request(path, options) {
    const response = await fetch(`${API_BASE}${path}`, options);
    const payload = await response.json();
    if (!response.ok) {
      const detail = payload.detail || {};
      throw new Error(detail.message || payload.message || "请求失败");
    }
    return payload;
  }

  async function handleSearch() {
    setLoading(true);
    setError("");
    setAnalysis(null);
    try {
      setData(await request(`/api/player?query_type=${queryType}&identifier=${identifier}`));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleAnalyze() {
    setLoading(true);
    setError("");
    try {
      const payload = await request("/api/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query_type: queryType, identifier, target }),
      });
      setData(payload);
      setAnalysis(payload.ai_report);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  const scores = data?.scores || [];
  return (
    <main className="app">
      <section className="toolbar">
        <div>
          <h1>Maimai AI Tracker</h1>
          <p>查分、展示 Best 50，并让 AI 帮你拆解提升路线。</p>
        </div>
        <div className="query">
          <select value={queryType} onChange={(e) => setQueryType(e.target.value)}>
            <option value="friend_code">好友码</option>
            <option value="qq">QQ</option>
          </select>
          <input value={identifier} onChange={(e) => setIdentifier(e.target.value)} placeholder="输入好友码或 QQ" />
          <select value={target} onChange={(e) => setTarget(e.target.value)}>
            <option value="冲分">冲分</option>
            <option value="补短板">补短板</option>
          </select>
          <button onClick={handleSearch} disabled={loading}><Search size={18} /> 查分</button>
          <button className="accent" onClick={handleAnalyze} disabled={loading}><Sparkles size={18} /> AI 分析</button>
        </div>
      </section>

      {error && <div className="error">{error}</div>}

      {data?.player && (
        <section className="summary">
          <div><span>PLAYER</span><strong>{data.player.name}</strong></div>
          <div><span>DX RATING</span><strong>{data.player.rating}</strong></div>
          <div><span>BEST 35</span><strong>{data.bests?.standard_total ?? "-"}</strong></div>
          <div><span>BEST 15</span><strong>{data.bests?.dx_total ?? "-"}</strong></div>
        </section>
      )}

      {analysis && (
        <section className="analysis">
          <h2><Sparkles size={20} /> AI 成绩分析</h2>
          <pre>{analysis}</pre>
        </section>
      )}

      {data?.recommendations?.length > 0 && (
        <section>
          <h2><Trophy size={20} /> 推荐练习曲</h2>
          <div className="cards compact">
            {data.recommendations.map((song) => <SongCard key={`${song.song_name}-${song.level}`} song={song} />)}
          </div>
        </section>
      )}

      {scores.length > 0 && (
        <section>
          <h2>Best 50</h2>
          <div className="cards">
            {scores.map((song) => <SongCard key={`${song.id}-${song.type}-${song.level_index}`} song={song} />)}
          </div>
        </section>
      )}
    </main>
  );
}

function SongCard({ song }) {
  return (
    <article className="song">
      <img src={song.jacket_url} alt="" loading="lazy" />
      <div>
        <h3>{song.song_name}</h3>
        <p>{song.difficulty} · {song.level}</p>
        {"achievements" in song && <strong>{Number(song.achievements).toFixed(4)}%</strong>}
        {song.rate && <span>{song.rate.toUpperCase()}</span>}
        {song.reason && <p className="reason">{song.reason}</p>}
      </div>
    </article>
  );
}

createRoot(document.getElementById("root")).render(<App />);
