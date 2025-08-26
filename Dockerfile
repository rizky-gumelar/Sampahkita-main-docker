# Menggunakan image Python sebagai base image
FROM python:3.9-slim

# Menentukan direktori kerja dalam container
WORKDIR /app

# Menyalin requirements.txt ke dalam container
COPY requirements.txt /app/

# Menginstall dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Menyalin seluruh proyek ke dalam container
COPY . /app/

# Membuat folder uploads di dalam container untuk menyimpan gambar yang diupload
# RUN mkdir /app/uploads

# Mengekspos port yang digunakan aplikasi Flask (port 5555)
EXPOSE 5555

# Menjalankan aplikasi Flask
CMD ["python", "app.py"]
