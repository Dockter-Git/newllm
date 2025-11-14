import boto3
import json
import os
from flask import Flask, request, jsonify, session, render_template_string
import uuid
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'mindmate_secret_2024')

# AWS Bedrock client
bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
table = dynamodb.Table('mindmate-conversations')

def invoke_nova_pro(prompt, max_tokens=500):
    """Invoke Amazon Nova Pro model"""
    try:
        body = {
            "inputText": prompt,
            "textGenerationConfig": {
                "maxTokenCount": max_tokens,
                "temperature": 0.7,
                "topP": 0.9
            }
        }
        
        response = bedrock.invoke_model(
            modelId='amazon.nova-pro-v1:0',
            body=json.dumps(body),
            contentType='application/json'
        )
        
        result = json.loads(response['body'].read())
        return result['results'][0]['outputText']
        
    except Exception as e:
        print(f"Bedrock error: {e}")
        return "I'm having trouble connecting right now. Please try again."

def get_conversation_history(session_id, limit=8):
    """Get recent conversation history"""
    try:
        response = table.query(
            KeyConditionExpression='session_id = :sid',
            ExpressionAttributeValues={':sid': session_id},
            ScanIndexForward=False,
            Limit=limit
        )
        return response.get('Items', [])
    except:
        return []

def save_conversation(session_id, user_msg, bot_response):
    """Save conversation to DynamoDB"""
    try:
        table.put_item(
            Item={
                'session_id': session_id,
                'timestamp': datetime.now().isoformat(),
                'user_message': user_msg,
                'bot_response': bot_response,
                'ttl': int(datetime.now().timestamp()) + (30 * 24 * 60 * 60)
            }
        )
    except Exception as e:
        print(f"Save error: {e}")

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message', '')
    session_id = session.get('session_id', str(uuid.uuid4()))
    session['session_id'] = session_id
    
    # Crisis detection
    crisis_words = ['suicide', 'kill myself', 'hurt myself', 'end it', 'want to die']
    if any(word in user_message.lower() for word in crisis_words):
        response = '🚨 I\'m very concerned about you. Please call KIRAN Mental Health Helpline at 1800-599-0019 (24/7, toll-free) immediately. You matter and help is available.'
        save_conversation(session_id, user_message, response)
        return jsonify({'response': response})
    
    # Build context
    history = get_conversation_history(session_id)
    context = ""
    if history:
        context = "\n\nPrevious conversation:\n"
        for exchange in reversed(history):
            context += f"User: {exchange.get('user_message', '')}\nMindMate: {exchange.get('bot_response', '')}\n\n"
    
    # Create prompt for Nova Pro
    prompt = f"""You are MindMate, a compassionate AI mental health companion. You provide empathetic, detailed support while maintaining professional boundaries.

Guidelines:
- Be warm, understanding, and non-judgmental
- Provide specific, actionable coping strategies
- Ask thoughtful follow-up questions
- Validate emotions and normalize experiences
- Reference previous conversations naturally
- For serious concerns, suggest professional help
- Keep responses conversational (3-5 sentences)
- Use encouraging language with appropriate emojis

{context}

Current message: "{user_message}"

Respond as MindMate with empathy and practical guidance:"""
    
    # Get response from Nova Pro
    ai_response = invoke_nova_pro(prompt, max_tokens=400)
    
    # Save conversation
    save_conversation(session_id, user_message, ai_response)
    
    return jsonify({'response': ai_response})

@app.route('/')
def home():
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
    
    # Same HTML template as before
    return render_template_string(HTML_TEMPLATE)

@app.route('/clear', methods=['POST'])
def clear_session():
    session['session_id'] = str(uuid.uuid4())
    return jsonify({'status': 'cleared'})

@app.route('/health')
def health():
    return jsonify({'status': 'healthy', 'model': 'amazon-nova-pro'})

# HTML template (same as before)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>🧠 MindMate - AI Mental Health Companion</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .container {
            background: rgba(255, 255, 255, 0.95);
            border-radius: 25px;
            box-shadow: 0 25px 50px rgba(0, 0, 0, 0.2);
            width: 100%;
            max-width: 900px;
            height: 80vh;
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            color: white;
            padding: 25px;
            text-align: center;
        }
        .header h1 { font-size: 2.2em; margin-bottom: 10px; }
        #chat {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            background: linear-gradient(to bottom, #f8f9ff, #ffffff);
        }
        .message { margin: 15px 0; }
        .user-msg { display: flex; justify-content: flex-end; }
        .user-msg .msg-content {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 20px;
            border-radius: 20px 20px 5px 20px;
            max-width: 70%;
        }
        .bot-msg { display: flex; align-items: flex-start; gap: 10px; }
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
            <p>💙 Powered by Amazon Nova Pro</p>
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
            .catch(() => addMessage('Connection error. Please try again.'));
        }
        
        function clearChat() {
            if (confirm('Start a new session?')) {
                fetch('/clear', {method: 'POST'})
                .then(() => {
                    document.getElementById('chat').innerHTML = '';
                    addMessage('Hello! 😊 I\'m MindMate, powered by Amazon Nova Pro. How are you feeling today?');
                });
            }
        }
        
        document.getElementById('input').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') send();
        });
        
        addMessage('Hello! 😊 I\'m MindMate, your AI mental health companion powered by Amazon Nova Pro. How are you feeling today?');
    </script>
</body>
</html>
"""

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)), debug=False)