import os
import boto3
from flask import Flask, render_template_string, request, jsonify, session
import google.generativeai as genai
import uuid
from datetime import datetime
import json

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'mindmate_secret_2024')

# AWS Configuration
dynamodb = boto3.resource('dynamodb', region_name=os.environ.get('AWS_REGION', 'us-east-1'))
table_name = 'mindmate-conversations'

# Configure Gemini API (will migrate to Bedrock later)
genai.configure(api_key=os.environ.get('GEMINI_API_KEY', 'AIzaSyB4pooEA4-z93UNGKqrA_UACqP8ADYSAIU'))
model = genai.GenerativeModel('gemini-1.5-flash')

def get_conversation_table():
    try:
        table = dynamodb.Table(table_name)
        return table
    except:
        return None

def save_conversation(session_id, user_message, bot_response):
    try:
        table = get_conversation_table()
        if table:
            table.put_item(
                Item={
                    'session_id': session_id,
                    'timestamp': datetime.now().isoformat(),
                    'user_message': user_message,
                    'bot_response': bot_response,
                    'ttl': int(datetime.now().timestamp()) + (30 * 24 * 60 * 60)  # 30 days TTL
                }
            )
    except Exception as e:
        print(f"DynamoDB error: {e}")

def get_conversation_history(session_id, limit=10):
    try:
        table = get_conversation_table()
        if table:
            response = table.query(
                KeyConditionExpression='session_id = :sid',
                ExpressionAttributeValues={':sid': session_id},
                ScanIndexForward=False,
                Limit=limit
            )
            return response.get('Items', [])
    except Exception as e:
        print(f"DynamoDB query error: {e}")
    return []

# Your existing HTML template here (same as app.py)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>🧠 MindMate - AI Mental Health Companion</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        
        .container {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(20px);
            border-radius: 25px;
            box-shadow: 0 25px 50px rgba(0, 0, 0, 0.2);
            width: 100%;
            max-width: 900px;
            height: 80vh;
            display: flex;
            flex-direction: column;
            overflow: hidden;
            animation: slideUp 0.8s ease-out;
        }
        
        .header {
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            color: white;
            padding: 25px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 2.2em;
            font-weight: 700;
            margin-bottom: 10px;
        }
        
        #chat {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            background: linear-gradient(to bottom, #f8f9ff, #ffffff);
        }
        
        .message {
            margin: 15px 0;
        }
        
        .user-msg {
            display: flex;
            justify-content: flex-end;
        }
        
        .user-msg .msg-content {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 20px;
            border-radius: 20px 20px 5px 20px;
            max-width: 70%;
        }
        
        .bot-msg {
            display: flex;
            align-items: flex-start;
            gap: 10px;
        }
        
        .bot-avatar {
            width: 40px;
            height: 40px;
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 1.2em;
        }
        
        .bot-msg .msg-content {
            background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);
            color: #333;
            padding: 15px 20px;
            border-radius: 5px 20px 20px 20px;
            max-width: 70%;
            line-height: 1.6;
        }
        
        .input-area {
            padding: 20px;
            background: white;
            border-top: 1px solid #eee;
            display: flex;
            gap: 15px;
            align-items: center;
        }
        
        #input {
            flex: 1;
            padding: 15px 20px;
            border: 2px solid #e0e7ff;
            border-radius: 25px;
            font-size: 16px;
            outline: none;
        }
        
        .btn {
            padding: 15px 25px;
            border: none;
            border-radius: 25px;
            cursor: pointer;
            font-size: 16px;
            font-weight: 500;
        }
        
        .send-btn {
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            color: white;
        }
        
        .clear-btn {
            background: linear-gradient(135deg, #ff6b6b 0%, #ffa500 100%);
            color: white;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🧠 MindMate</h1>
            <p>💙 Your AI Mental Health Companion - Now on AWS</p>
        </div>
        
        <div id="chat"></div>
        
        <div class="input-area">
            <input type="text" id="input" placeholder="Share what's on your mind...">
            <button class="btn send-btn" onclick="send()">📤 Send</button>
            <button class="btn clear-btn" onclick="clearChat()">🔄 New</button>
        </div>
    </div>
    
    <script>
        function addMessage(content, isUser = false) {
            const chat = document.getElementById('chat');
            const div = document.createElement('div');
            div.className = 'message ' + (isUser ? 'user-msg' : 'bot-msg');
            
            if (isUser) {
                div.innerHTML = '<div class="msg-content">' + content + '</div>';
            } else {
                div.innerHTML = '<div class="bot-avatar">🤖</div><div class="msg-content">' + content + '</div>';
            }
            
            chat.appendChild(div);
            chat.scrollTop = chat.scrollHeight;
        }
        
        function send() {
            const input = document.getElementById('input');
            const message = input.value.trim();
            
            if (!message) return;
            
            addMessage(message, true);
            input.value = '';
            
            fetch('/chat', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({message: message})
            })
            .then(response => response.json())
            .then(data => addMessage(data.response))
            .catch(error => addMessage('Connection error. Please try again.'));
        }
        
        function clearChat() {
            if (confirm('Start a new session?')) {
                fetch('/clear', {method: 'POST'})
                .then(() => {
                    document.getElementById('chat').innerHTML = '';
                    addMessage('Hello! I\\'m MindMate. How are you feeling today?');
                });
            }
        }
        
        document.getElementById('input').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') send();
        });
        
        // Initial message
        addMessage('Hello! 😊 I\\'m MindMate, your AI mental health companion. How are you feeling today?');
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
    return render_template_string(HTML_TEMPLATE)

@app.route('/chat', methods=['POST'])
def chat():
    try:
        user_message = request.json.get('message', '')
        session_id = session.get('session_id', str(uuid.uuid4()))
        
        # Crisis detection
        crisis_words = ['suicide', 'kill myself', 'hurt myself', 'end it', 'want to die']
        if any(word in user_message.lower() for word in crisis_words):
            response = '🚨 I\\'m very concerned about you. Please call KIRAN Mental Health Helpline at 1800-599-0019 (24/7, toll-free) immediately.'
            save_conversation(session_id, user_message, response)
            return jsonify({'response': response})
        
        # Get conversation history from DynamoDB
        history = get_conversation_history(session_id, 8)
        context = ""
        if history:
            context = "\\n\\nPrevious conversation:\\n"
            for exchange in reversed(history):
                context += f"User: {exchange.get('user_message', '')}\\nMindMate: {exchange.get('bot_response', '')}\\n\\n"
        
        # Generate response
        prompt = f"""
You are MindMate, a compassionate AI mental health companion. Provide detailed, empathetic support.

Guidelines:
- Remember and reference previous conversations naturally
- Provide detailed, easy-to-understand explanations
- Give specific, actionable advice with clear steps
- Validate emotions and normalize experiences
- Ask thoughtful follow-up questions
- Use encouraging language

{context}

Current message: "{user_message}"

Respond with detailed empathy and practical guidance:"""
        
        response = model.generate_content(prompt)
        ai_response = response.text.strip()
        
        # Save to DynamoDB
        save_conversation(session_id, user_message, ai_response)
        
        return jsonify({'response': ai_response})
        
    except Exception as e:
        return jsonify({'response': 'I\\'m experiencing technical difficulties but I\\'m still here for you. 💙'})

@app.route('/clear', methods=['POST'])
def clear_session():
    session['session_id'] = str(uuid.uuid4())
    return jsonify({'status': 'cleared'})

@app.route('/health')
def health():
    return jsonify({'status': 'healthy', 'service': 'mindmate-aws'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)), debug=False)