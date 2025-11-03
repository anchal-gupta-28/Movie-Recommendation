from flask import Flask, jsonify, request
from flask_cors import CORS
import pandas as pd
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)
CORS(app)

# ✅ Load your movies dataset
try:
    csv_path = os.path.join(os.path.dirname(__file__), "movies.csv")
    movies_data = pd.read_csv(csv_path)
    print(f"✅ CSV loaded successfully: {len(movies_data)} rows")
except Exception as e:
    print("❌ Error loading CSV:", e)
    movies_data = pd.DataFrame()  # empty dataframe as fallback

#  Print columns for debugging
print("Columns in CSV:", list(movies_data.columns))

#  Define the features we’ll use
selected_features = ['genres', 'keywords', 'tagline', 'cast', 'director']

#  Ensure all selected columns exist and are filled
for feature in selected_features:
    if feature not in movies_data.columns:
        print(f"⚠️ Missing column: {feature} — creating empty column")
        movies_data[feature] = ''
    else:
        movies_data[feature] = movies_data[feature].fillna('')

# Combine features into one text column
combined_features = (
    movies_data['genres'] + ' ' +
    movies_data['keywords'] + ' ' +
    movies_data['tagline'] + ' ' +
    movies_data['cast'] + ' ' +
    movies_data['director']
).fillna('').astype(str)

# Print sample to verify data
print("\n🔍 Sample combined features:")
print(combined_features.head())

#  Check for empty combined features
if combined_features.str.strip().eq('').all():
    print("❌ All combined features are empty! Check your CSV data.")
else:
    print(" Combined features look fine.")

#  Vectorize text data
vectorizer = TfidfVectorizer(stop_words='english')

try:
    feature_vectors = vectorizer.fit_transform(combined_features)
    print("✅ TF-IDF vectorization successful.")
except ValueError as e:
    print("❌ Error during TF-IDF vectorization:", e)
    feature_vectors = None

#  Compute cosine similarity (if vectorization worked)
if feature_vectors is not None:
    similarity = cosine_similarity(feature_vectors)
else:
    similarity = None


# ===========================
# 🔹 ROUTE 1: HOME TEST ROUTE
# ===========================
@app.route('/')
def home():
    return jsonify({"message": "Netflix Recommendation Backend is running!"})


# ===================================
# 🔹 ROUTE 2: RECOMMEND MOVIES BY NAME
# ===================================
@app.route('/recommend', methods=['GET'])
def recommend():
    if similarity is None:
        return jsonify({"error": "Model not initialized properly. Check your CSV file."})

    movie_name = request.args.get('movie')
    if not movie_name:
        return jsonify({"error": "Please provide a movie name (e.g., /recommend?movie=Avatar)"}), 400

    movie_name = movie_name.strip().lower()

    #  Match input movie to dataset
    all_titles = movies_data['title'].astype(str).str.lower().tolist()

    if movie_name not in all_titles:
        return jsonify({"error": f"Movie '{movie_name}' not found in dataset."}), 404

    movie_index = all_titles.index(movie_name)
    similarity_scores = list(enumerate(similarity[movie_index]))

    #  Sort and get top 10 recommendations
    sorted_similar_movies = sorted(similarity_scores, key=lambda x: x[1], reverse=True)[1:11]
    recommended_movies = [movies_data.iloc[i[0]]['title'] for i in sorted_similar_movies]

    return jsonify({
        "requested_movie": movie_name,
        "recommendations": recommended_movies
    })


#  Run Flask app
if __name__ == '__main__':
    app.run(debug=True)
