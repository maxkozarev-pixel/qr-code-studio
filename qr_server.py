#!/usr/bin/env python3
from flask import Flask, request, send_file, render_template_string, jsonify
import io
import qrcode
import cv2
import numpy as np

app = Flask(__name__)

HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>QR Code Generator</title>
    <meta charset="UTF-8">
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 600px;
            margin: 50px auto;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
        }
        h1 { text-align: center; color: #333; margin-bottom: 30px; }
        input, button {
            width: 100%;
            padding: 12px;
            margin: 10px 0;
            border: 2px solid #ddd;
            border-radius: 8px;
            font-size: 16px;
        }
        button {
            background: #667eea;
            color: white;
            cursor: pointer;
            border: none;
            font-weight: bold;
        }
        button:hover { background: #764ba2; }
        .result { text-align: center; margin-top: 20px; }
        img { max-width: 300px; margin: 20px 0; border-radius: 10px; }
        .section {
            margin-top: 30px;
            padding-top: 20px;
            border-top: 2px solid #f0f0f0;
        }
        .decoded {
            background: #e8f5e9;
            padding: 15px;
            border-radius: 8px;
            word-break: break-all;
            margin-top: 15px;
        }
    </style>
</head>
<body>
<div class="container">
    <h1>✨ QR Code Studio ✨</h1>
    
    <div>
        <h3>📝 Генерация QR-кода</h3>
        <input type="text" id="data" placeholder="Введите текст или ссылку" value="https://github.com">
        <button onclick="generateQR()">Создать QR-код</button>
        <div id="result" class="result"></div>
    </div>
    
    <div class="section">
        <h3>📷 Распознавание QR-кода</h3>
        <input type="file" id="fileInput" accept="image/*">
        <button onclick="decodeQR()">Распознать QR</button>
        <div id="decodeResult" class="result"></div>
    </div>
</div>

<script>
async function generateQR() {
    const data = document.getElementById('data').value;
    if (!data) {
        alert('Введите данные');
        return;
    }
    const url = `/generate?data=${encodeURIComponent(data)}`;
    const response = await fetch(url);
    const blob = await response.blob();
    const imgUrl = URL.createObjectURL(blob);
    document.getElementById('result').innerHTML = `
        <img src="${imgUrl}" alt="QR Code">
        <br>
        <a href="${imgUrl}" download="qrcode.png"><button style="background: #4CAF50;">💾 Скачать PNG</button></a>
    `;
}

async function decodeQR() {
    const file = document.getElementById('fileInput').files[0];
    if (!file) {
        alert('Выберите файл с QR-кодом');
        return;
    }
    const formData = new FormData();
    formData.append('image', file);
    const response = await fetch('/decode', { method: 'POST', body: formData });
    const result = await response.json();
    if (result.success) {
        document.getElementById('decodeResult').innerHTML = `
            <div class="decoded">
                <strong>✅ Результат распознавания:</strong><br>
                <code style="font-size: 14px;">${result.data}</code>
            </div>
        `;
    } else {
        document.getElementById('decodeResult').innerHTML = `
            <div class="decoded" style="background: #ffebee; color: #c62828;">
                ❌ QR-код не найден. Попробуйте другое изображение.
            </div>
        `;
    }
}
</script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/generate')
def generate():
    data = request.args.get('data', 'Hello')
    qr = qrcode.QRCode(version=5, box_size=10, border=4)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white").convert('RGB')
    img_io = io.BytesIO()
    img.save(img_io, 'PNG')
    img_io.seek(0)
    return send_file(img_io, mimetype='image/png')

@app.route('/decode', methods=['POST'])
def decode():
    if 'image' not in request.files:
        return jsonify({'success': False, 'error': 'No file'})
    
    file = request.files['image']
    img_bytes = file.read()
    nparr = np.frombuffer(img_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if img is None:
        return jsonify({'success': False, 'error': 'Invalid image'})
    
    detector = cv2.QRCodeDetector()
    data, _, _ = detector.detectAndDecode(img)
    
    if data:
        return jsonify({'success': True, 'data': data})
    else:
        return jsonify({'success': False, 'error': 'QR not found'})

if __name__ == '__main__':
    print("\n" + "="*50)
    print("🚀 QR Code Сервер запущен!")
    print("="*50)
    print("📱 Откройте в браузере: http://localhost:5000")
    print("🌐 Доступно по адресу: http://192.168.0.132:5000")
    print("💡 Для остановки нажмите Ctrl+C")
    print("="*50 + "\n")
    app.run(host='0.0.0.0', port=8000, debug=False)
