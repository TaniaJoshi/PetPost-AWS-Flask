from flask import Flask, render_template, request, redirect
import boto3
import json
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

S3_BUCKET = 'mystaticwebsite-tjoshi2025'      
S3_REGION = 'us-east-2'             
s3 = boto3.client('s3')

DATA_FILE = 'pets.json'
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, 'w') as f:
        json.dump([], f)

@app.route('/')
def index():
    with open(DATA_FILE, 'r') as f:
        pets = json.load(f)
    return render_template('index.html', pets=pets)

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if request.method == 'POST':
        name = request.form['name']
        breed = request.form['breed']
        age = request.form['age']
        image = request.files['image']

        # ✅ Safety check to avoid empty uploads
        if image.filename == '':
            return "No image selected", 400

        filename = secure_filename(image.filename)
        s3.upload_fileobj(image, S3_BUCKET, filename)
        image_url = f"https://{S3_BUCKET}.s3.{S3_REGION}.amazonaws.com/{filename}"

        pet = {
            'name': name,
            'breed': breed,
            'age': age,
            'image_url': image_url
        }

        with open(DATA_FILE, 'r+') as f:
            pets = json.load(f)
            pets.append(pet)
            f.seek(0)
            json.dump(pets, f)

        return redirect('/')
    return render_template('upload.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
