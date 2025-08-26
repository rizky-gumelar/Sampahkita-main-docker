from flask import Flask, request, redirect, url_for, render_template, jsonify
from werkzeug.utils import secure_filename
import os
import tensorflow as tf
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.image import img_to_array
from PIL import Image
import numpy as np
import json

# Inisialisasi Flask
app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}

# Load model (.keras file)
model = load_model("sampah_classifier_moblienetV2(last).keras")
# Memuat class labels dari file JSON
with open('class_labels_mobilenet(12class)(last).json', 'r') as json_file:
    class_labels = json.load(json_file)
# Membalik dictionary class_indices untuk mendapatkan label berdasarkan indeks
label_map = {v: k for k, v in class_labels.items()}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# Preprocess image function
def preprocess_image(image, target_size=(150, 150)):
    # Ubah ukuran gambar ke ukuran yang diterima model
    if image.mode != "RGB":
        image = image.convert("RGB")
    image = image.resize(target_size)
    image = img_to_array(image)
    image = np.expand_dims(image, axis=0)  # Tambahkan dimensi batch
    image = image / 255.0  # Normalisasi, sesuaikan sesuai kebutuhan model
    return image

# Route untuk prediksi
@app.route('/', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        if 'file' not in request.files:
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            return redirect(request.url)
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            image = Image.open(filepath)
            # Preprocess the image
            processed_image = preprocess_image(image)
            # Buat prediksi menggunakan model
            predictions = model.predict(processed_image)
            predicted_class = np.argmax(predictions, axis=1)[0]  # Mendapatkan kelas prediksi

            # Mengambil nama kelas dari indeks
            predicted_class_label = label_map[predicted_class]

            # Return hasil prediksi
            response = {
                "predicted_class": (predicted_class_label),
                "confidence": float(np.max(predictions))  # Nilai confidence tertinggi
            }
            return render_template('result.html', image=filepath, response=response)
    return render_template('index.html')

# Main entry point
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5555))
    app.run(host="0.0.0.0", port=port)
    # app.run(host="0.0.0.0", port=5000)
    # app.run(debug=True)