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
    <title>QR Code Studio</title>
    <meta charset="UTF-8">
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            max-width: 600px;
            margin: 50px auto;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }
        h1 { text-align: center; color: #333; margin-bottom: 30px; }
        h3 { color: #667eea; margin-top: 0; }
        input, button {
            width: 100%;
            padding: 12px;
            margin: 10px 0;
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            font-size: 16px;
            box-sizing: border-box;
        }
        input:focus {
            outline: none;
            border-color: #667eea;
        }
        button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            cursor: pointer;
            border: none;
            font-weight: bold;
            transition: transform 0.2s;
        }
        button:hover {
            transform: translateY(-2px);
        }
        .result {
            text-align: center;
            margin-top: 20px;
        }
        img {
            max-width: 280px;
            margin: 15px 0;
            border-radius: 10px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }
        .section {
            margin-top: 30px;
            padding-top: 20px;
            border-top: 2px solid #f0f0f0;
        }
        .decoded {
            background: #e8f5e9;
            padding: 15px;
            border-radius: 10px;
            word-break: break-all;
            margin-top: 15px;
            text-align: left;
        }
        .error {
            background: #ffebee;
            color: #c62828;
        }
        .download-btn {
            background: #4CAF50;
            margin-top: 5px;
        }
        .status {
            padding: 10px;
            border-radius: 8px;
            margin-top: 10px;
            font-size: 14px;
        }
        .success {
            background: #d4edda;
            color: #155724;
        }
    </style>
</head>
<body>
<div class="container">
    <h1>✨ QR Code Studio</h1>
    
    <div>
        <h3>📝 Создать QR-код</h3>
        <input type="text" id="data" placeholder="Введите текст или ссылку" value="https://github.com">
        <button onclick="generateQR()">🚀 Сгенерировать</button>
        <div id="result" class="result"></div>
    </div>
    
    <div class="section">
        <h3>📷 Распознать QR-код</h3>
        <input type="file" id="fileInput" accept="image/*">
        <button onclick="decodeQR()">🔍 Распознать</button>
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
    try {
        const response = await fetch(url);
        const blob = await response.blob();
        const imgUrl = URL.createObjectURL(blob);
        document.getElementById('result').innerHTML = `
            <img src="${imgUrl}" alt="QR Code">
            <br>
            <a href="${imgUrl}" download="qrcode.png"><button class="download-btn">💾 Скачать PNG</button></a>
            <div class="status success">✅ QR-код создан!</div>
        `;
    } catch(e) {
        document.getElementById('result').innerHTML = `<div class="status error">❌ Ошибка создания</div>`;
    }
}

async function decodeQR() {
    const file = document.getElementById('fileInput').files[0];
    if (!file) {
        alert('Выберите файл с QR-кодом');
        return;
    }
    const formData = new FormData();
    formData.append('image', file);
    try {
        const response = await fetch('/decode', { method: 'POST', body: formData });
        const result = await response.json();
        if (result.success) {
            document.getElementById('decodeResult').innerHTML = `
                <div class="decoded">
                    <strong>✅ Расшифровано:</strong><br>
                    <code style="font-size: 14px; word-break: break-all;">${result.data}</code>
                </div>
            `;
        } else {
            document.getElementById('decodeResult').innerHTML = `
                <div class="decoded error">
                    ❌ QR-код не найден
                </div>
            `;
        }
    } catch(e) {
        document.getElementById('decodeResult').innerHTML = `<div class="decoded error">❌ Ошибка распознавания</div>`;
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
    print("📱 Откройте в браузере: http://localhost:8000")
    print("🌐 Доступно по адресу: http://192.168.0.132:8000")
    print("💡 Для остановки нажмите Ctrl+C")
    print("="*50 + "\n")
    app.run(host='0.0.0.0', port=8000, debug=False)
