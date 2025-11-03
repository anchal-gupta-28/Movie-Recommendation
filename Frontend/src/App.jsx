import React, { useState } from "react";
import "./App.css";

function App() {
  const [movie, setMovie] = useState("");
  const [recommendations, setRecommendations] = useState([]);
  const [error, setError] = useState("");

  const getRecommendations = async () => {
    setError("");
    try {
      const res = await fetch(`http://127.0.0.1:5000/recommend?movie=${movie}`);
      const data = await res.json();
      if (data.recommendations) {
        setRecommendations(data.recommendations || []);
      } else {
        setError("No recommendations found.");
      }
    } catch (err) {
      setError("Backend not reachable. Is Flask running?");
    }
  };

  return (
    <div className="app">
      <h1>🎬 Movie Recommender</h1>
      <div className="search-bar">
        <input
          type="text"
          placeholder="Enter a movie name..."
          value={movie}
          onChange={(e) => setMovie(e.target.value)}
        />
        <button onClick={getRecommendations}>Get Recommendations</button>
      </div>

      {error && <p className="error">{error}</p>}

      <div className="movie-list">
        {recommendations.map((title, i) => (
          <div key={i} className="movie-card">
            {i + 1}. {title}
          </div>
        ))}
      </div>
    </div>
  );
}

export default App;
