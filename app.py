from flask import Flask, request, jsonify, render_template
import mysql.connector
from config import db_config

app = Flask(__name__)

def get_db_connection():
    return mysql.connector.connect(**db_config)

# ---------------- Home Route ----------------
@app.route('/')
def home():
    return render_template('index.html')  # serve the frontend

# ---------------- PET API ----------------
@app.route('/api/pets', methods=['GET'])
def api_get_pets():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM pets")
    pets = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(pets)

@app.route('/api/pet/<int:pet_id>', methods=['GET'])
def api_get_pet(pet_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM pets WHERE id = %s", (pet_id,))
    pet = cursor.fetchone()
    cursor.close()
    conn.close()
    if pet:
        return jsonify(pet)
    return jsonify({"error": "Pet not found"}), 404

@app.route('/api/pet', methods=['POST'])
def api_add_pet():
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO pets (name, breed, age, owner_name, owner_contact) VALUES (%s, %s, %s, %s, %s)",
        (data['name'], data['breed'], data['age'], data['owner_name'], data['owner_contact'])
    )
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "Pet added successfully!"}), 201

@app.route('/api/pet/<int:pet_id>', methods=['PUT'])
def api_update_pet(pet_id):
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE pets SET name=%s, breed=%s, age=%s, owner_name=%s, owner_contact=%s
        WHERE id=%s
    """, (data['name'], data['breed'], data['age'], data['owner_name'], data['owner_contact'], pet_id))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "Pet updated successfully"})

@app.route('/api/pet/<int:pet_id>', methods=['DELETE'])
def api_delete_pet(pet_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM pets WHERE id = %s", (pet_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "Pet deleted successfully"})

# ---------------- Run App ----------------
if __name__ == '__main__':
    app.run(debug=True)
