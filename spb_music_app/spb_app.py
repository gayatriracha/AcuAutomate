#!/usr/bin/env python3
"""
SPB Retro Tape Recorder Web App
A tribute to the legendary SP Balasubrahmanyam
"""

from flask import Flask, render_template, jsonify, request
import json
import os

app = Flask(__name__)

# Load songs database
def load_songs():
    """Load songs from JSON database"""
    json_path = os.path.join(os.path.dirname(__file__), 'data', 'spb_songs.json')
    with open(json_path, 'r', encoding='utf-8') as f:
        return json.load(f)

@app.route('/')
def index():
    """Main page with tape recorder interface"""
    return render_template('index.html')

@app.route('/api/songs')
def get_songs():
    """API endpoint to get all songs"""
    songs = load_songs()
    return jsonify(songs)

@app.route('/api/search')
def search_songs():
    """API endpoint to search songs"""
    query = request.args.get('q', '').lower()
    year = request.args.get('year', '')
    decade = request.args.get('decade', '')
    
    songs = load_songs()
    filtered_songs = songs['songs']
    
    # Filter by search query
    if query:
        filtered_songs = [
            song for song in filtered_songs
            if query in song['title'].lower() or
               query in song['movie'].lower() or
               query in song['music_director'].lower() or
               any(query in singer.lower() for singer in song['singers'])
        ]
    
    # Filter by year
    if year:
        filtered_songs = [song for song in filtered_songs if str(song['year']) == year]
    
    # Filter by decade
    if decade:
        decade_start = int(decade)
        filtered_songs = [
            song for song in filtered_songs
            if decade_start <= song['year'] < decade_start + 10
        ]
    
    return jsonify({'songs': filtered_songs, 'count': len(filtered_songs)})

@app.route('/api/stats')
def get_stats():
    """Get statistics about the collection"""
    songs = load_songs()
    all_songs = songs['songs']
    
    decades = {}
    music_directors = {}
    
    for song in all_songs:
        decade = (song['year'] // 10) * 10
        decades[decade] = decades.get(decade, 0) + 1
        
        md = song['music_director']
        music_directors[md] = music_directors.get(md, 0) + 1
    
    return jsonify({
        'total_songs': len(all_songs),
        'decades': decades,
        'top_music_directors': sorted(music_directors.items(), key=lambda x: x[1], reverse=True)[:10]
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
