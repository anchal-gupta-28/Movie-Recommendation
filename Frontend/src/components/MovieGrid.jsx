import React from "react";
import MovieCard from "./MovieCard";
import "./MovieGrid.css";

const MovieGrid = ({ movies }) => {
  if (!movies.length) return <p className="status">Start searching for movies!</p>;

  return (
    <div className="movie-grid">
      {movies.map((movie, index) => (
        <MovieCard key={index} movie={movie} />
      ))}
    </div>
  );
};

export default MovieGrid;
