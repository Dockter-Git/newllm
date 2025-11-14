import os
from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/')
def home():
    return '''
    <html>
    <head><title>MindMate Test</title></head>
    <body>
        <h1>🧠 MindMate is Working!</h1>
        <p>Deployment successful on AWS App Runner</p>
        <p><a href="/health">Health Check</a></p>
    </body>
    </html>
    '''

@app.route('/health')
def health():
    return jsonify({'status': 'healthy', 'service': 'mindmate'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))