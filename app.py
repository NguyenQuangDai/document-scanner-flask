from flask import Flask, request, jsonify, send_file, render_template
from flask_cors import CORS
from utils import decode_image, encode_image, process_document, build_pdf
import time

app = Flask(__name__)
CORS(app)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/process', methods=['POST'])
def process_image():
    try:
        data = request.json
        img = decode_image(data['image'])
        block_size = int(data.get('blockSize', 21))
        c_val = int(data.get('cVal', 15))

        result = process_document(img, block_size, c_val)

        return jsonify({'image': encode_image(result)})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/export_pdf', methods=['POST'])
def export_pdf():
    try:
        data = request.json
        images_b64 = data.get('images', [])
        if not images_b64:
            return jsonify({'error': 'Không có ảnh nào'}), 400

        pdf_buffer = build_pdf(images_b64)

        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name='Tai_Lieu_Quet.pdf'
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
