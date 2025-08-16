# app.py
# This is the Python script that runs the backend server.
from flask import Flask, request, jsonify, render_template, send_from_directory # Import send_from_directory to serve files directly.
import pandas as pd # Pandas is used for data manipulation and analysis.
from flask_cors import CORS # Flask-CORS is needed to allow cross-origin requests from the HTML file.

app = Flask(__name__)
CORS(app) # Enable CORS for all routes.

# Load the CSV data into a pandas DataFrame.
try:
    df = pd.read_csv('counselling_data.csv')
    # Clean the column names by removing special characters like '▲▼' and any extra whitespace.
    if df is not None:
        df.columns = df.columns.str.strip().str.replace('▲▼', '')
    print("Data loaded successfully and column headers cleaned.")
except FileNotFoundError:
    print("Error: 'counselling_data.csv' not found.")
    df = None

# New route to serve the styles.css file directly.
@app.route('/styles.css')
def serve_css():
    return open('styles.css').read(), {'Content-Type': 'text/css'}

# This is the main route for our web app.
@app.route('/')
def index():
    # It serves the HTML file from the templates folder.
    return open('index.html').read()

# This new route returns the list of unique programs for the dropdown.
@app.route('/get_programs', methods=['GET'])
def get_programs():
    if df is None: # Check if the data was loaded successfully.
        return jsonify({"error": "Data file not found."}), 500
    
    # Get all unique program names from the 'Program' column, convert to a list, and sort them.
    unique_programs = sorted(df['Program'].dropna().unique().tolist())
    
    return jsonify(unique_programs) # Return the list as JSON.

# This route handles the college recommendation logic.
@app.route('/recommend', methods=['POST'])
def recommend():
    if df is None: # Check if the data was loaded successfully.
        return jsonify({"error": "Data file not found."}), 500

    data = request.json # Get the JSON data sent from the frontend.
    user_rank = int(data.get('rank')) # Extract the user's rank.
    user_quota = data.get('quota') # Extract the user's quota.
    user_category = data.get('category') # Extract the user's category.
    user_program = data.get('program') # Extract the user's program from the dropdown.

    # Filter the DataFrame based on the user's input.
    # The condition is changed to check if the user's rank is less than or equal to the closing rank.
    filtered_df = df[
        (df['Quota'] == user_quota) &
        (df['Category'] == user_category) &
        (df['Program'] == user_program) &
        (pd.to_numeric(df['Closing Rank'], errors='coerce') >= user_rank)
    ].copy() # Create a copy to avoid a SettingWithCopyWarning.

    # Sort the filtered results by Closing Rank in ascending order.
    # Lower ranks are better, so we sort from lowest to highest.
    filtered_df['Closing Rank'] = pd.to_numeric(filtered_df['Closing Rank'], errors='coerce')
    filtered_df.sort_values(by='Closing Rank', inplace=True)

    # Group the results by 'Round' and take the top 10 for each round.
    recommendations = {}
    for round_name, group in filtered_df.groupby('Round'):
        top_10 = group.head(10).to_dict('records') # Get the first 10 rows and convert them to a list of dictionaries.
        recommendations[round_name] = top_10 # Store the results in our recommendations dictionary.

    return jsonify(recommendations) # Return the results as JSON.

if __name__ == '__main__':
    # Flask-CORS is needed for your browser to allow the frontend and backend to talk to each other.
    app.run(host='0.0.0.0', port=5000) # Run the Flask app on all available IP addresses on port 5000.