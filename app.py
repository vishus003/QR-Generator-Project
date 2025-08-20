from flask import Flask, render_template, request, url_for, send_from_directory
import qrcode
import os
import uuid

app = Flask(__name__)

# Folders config
app.config['QR_FOLDER'] = os.path.join('static', 'qr_codes')

# Create folder if not exists
os.makedirs(app.config['QR_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/create', methods=['POST'])
def create_form():
    form_title = request.form.get('form_title')
    data_type = request.form.get('data_type')

    if not form_title:
        return "Form Title is required!", 400

    # Generate QR content based on type
    if data_type == "url":
        content = request.form.get('form_url')
    elif data_type == "text":
        content = request.form.get('form_text')
    elif data_type == "contact":
        name = request.form.get('contact_name')
        phone = request.form.get('contact_phone')
        content = f"BEGIN:VCARD\nVERSION:3.0\nFN:{name}\nTEL:{phone}\nEND:VCARD"
    elif data_type == "wifi":
        ssid = request.form.get('wifi_ssid')
        password = request.form.get('wifi_password')
        encryption = request.form.get('wifi_encryption')
        content = f"WIFI:T:{encryption};S:{ssid};P:{password};;"
    else:
        return "Invalid QR type!", 400

    if not content:
        return "No content provided for QR code!", 400

    # Safe filename for QR
    safe_title = "".join(c if c.isalnum() else "_" for c in form_title)
    qr_filename = f"{safe_title}_{uuid.uuid4().hex}.png"
    qr_path = os.path.join(app.config['QR_FOLDER'], qr_filename)

    # Generate QR
    qrcode.make(content).save(qr_path)
    qr_url = url_for('static', filename=f'qr_codes/{qr_filename}')

    return render_template(
        'result.html',
        form_title=form_title,
        form_url=content,
        qr_code_url=qr_url,
        qr_code_filename=qr_filename,
        data_type=data_type
    )

@app.route('/download/<filename>')
def download_qr(filename):
    return send_from_directory(
        app.config['QR_FOLDER'],
        filename,
        as_attachment=True,
        download_name=filename
    )

if __name__ == '__main__':
    # Mobile access enable
    app.run(debug=True, host='0.0.0.0', port=5000)
