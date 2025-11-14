import os
import boto3
from flask import Flask, render_template_string, request, jsonify, session
import google.generativeai as genai
import uuid
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'mindmate_secret_2024')

# Configure Gemini API
genai.configure(api_key=os.environ.get('GEMINI_API_KEY', 'AIzaSyB4pooEA4-z93UNGKqrA_UACqP8ADYSAIU'))
model = genai.GenerativeModel('gemini-1.5-flash')

# AWS DynamoDB setup
try:
    dynamodb = boto3.resource('dynamodb', region_name=os.environ.get('AWS_REGION', 'ap-south-1'))
    table = dynamodb.Table('mindmate-ai-conversations')
except:
    dynamodb = None
    table = None

# Fallback session storage
conversations = {}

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
        
        @keyframes slideUp {
            from { opacity: 0; transform: translateY(50px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .header {
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            color: white;
            padding: 25px;
            text-align: center;
            position: relative;
            overflow: hidden;
        }
        
        .header::before {
            content: '';
            position: absolute;
            top: -50%;
            left: -50%;
            width: 200%;
            height: 200%;
            background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
            animation: float 6s ease-in-out infinite;
        }
        
        @keyframes float {
            0%, 100% { transform: translateY(0px) rotate(0deg); }
            50% { transform: translateY(-20px) rotate(180deg); }
        }
        
        .header h1 {
            font-size: 2.2em;
            font-weight: 700;
            margin-bottom: 10px;
            position: relative;
            z-index: 1;
        }
        
        .header p {
            font-size: 1.1em;
            opacity: 0.9;
            position: relative;
            z-index: 1;
        }
        
        .brain-icon {
            font-size: 3em;
            animation: pulse 2s infinite;
            display: inline-block;
            margin-right: 15px;
        }
        
        @keyframes pulse {
            0% { transform: scale(1); }
            50% { transform: scale(1.1); }
            100% { transform: scale(1); }
        }
        
        #chat {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            background: linear-gradient(to bottom, #f8f9ff, #ffffff);
        }
        
        .message {
            margin: 15px 0;
            animation: messageSlide 0.5s ease-out;
        }
        
        @keyframes messageSlide {
            from { opacity: 0; transform: translateX(-20px); }
            to { opacity: 1; transform: translateX(0); }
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
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.3);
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
            flex-shrink: 0;
            animation: bounce 2s infinite;
        }
        
        @keyframes bounce {
            0%, 20%, 50%, 80%, 100% { transform: translateY(0); }
            40% { transform: translateY(-5px); }
            60% { transform: translateY(-3px); }
        }
        
        .bot-msg .msg-content {
            background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);
            color: #333;
            padding: 15px 20px;
            border-radius: 5px 20px 20px 20px;
            max-width: 70%;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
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
            transition: all 0.3s ease;
            background: #f8faff;
        }
        
        #input:focus {
            border-color: #4facfe;
            background: white;
            box-shadow: 0 0 0 3px rgba(79, 172, 254, 0.1);
        }
        
        .btn {
            padding: 15px 25px;
            border: none;
            border-radius: 25px;
            cursor: pointer;
            font-size: 16px;
            font-weight: 500;
            transition: all 0.3s ease;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .send-btn {
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            color: white;
        }
        
        .send-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(79, 172, 254, 0.3);
        }
        
        .clear-btn {
            background: linear-gradient(135deg, #ff6b6b 0%, #ffa500 100%);
            color: white;
        }
        
        .clear-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(255, 107, 107, 0.3);
        }
        
        .typing {
            display: none;
            align-items: center;
            gap: 10px;
            padding: 10px 20px;
        }
        
        .typing-dots {
            display: flex;
            gap: 4px;
        }
        
        .typing-dots span {
            width: 8px;
            height: 8px;
            background: #4facfe;
            border-radius: 50%;
            animation: typing 1.4s infinite;
        }
        
        .typing-dots span:nth-child(2) { animation-delay: 0.2s; }
        .typing-dots span:nth-child(3) { animation-delay: 0.4s; }
        
        @keyframes typing {
            0%, 60%, 100% { transform: translateY(0); }
            30% { transform: translateY(-10px); }
        }
        
        .mood-btn {
            display: inline-block;
            padding: 8px 15px;
            margin: 5px;
            background: rgba(79, 172, 254, 0.1);
            border: 1px solid #4facfe;
            border-radius: 20px;
            cursor: pointer;
            font-size: 14px;
            transition: all 0.3s ease;
        }
        
        .mood-btn:hover {
            background: #4facfe;
            color: white;
            transform: translateY(-2px);
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1><span class="brain-icon">🧠</span>MindMate</h1>
            <p>💙 Your AI Mental Health Companion - I remember our conversations</p>
        </div>
        
        <div id="chat"></div>
        
        <div class="typing" id="typing">
            <div class="bot-avatar">🤖</div>
            <div class="typing-dots">
                <span></span><span></span><span></span>
            </div>
            <span>MindMate is thinking...</span>
        </div>
        
        <div class="input-area">
            <input type="text" id="input" placeholder="Share what's on your mind... I'm here to listen 💙">
            <button class="btn send-btn" type="button">📤 Send</button>
            <button class="btn clear-btn" type="button" onclick="clearChat()">🔄 New</button>
        </div>
    </div>
    
    <script>
        console.log('MindMate UI Loaded');
        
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
            setTimeout(() => {
                chat.scrollTop = chat.scrollHeight;
            }, 100);
        }
        
        function showTyping() {
            const typing = document.getElementById('typing');
            typing.style.display = 'flex';
            setTimeout(() => {
                document.getElementById('chat').scrollTop = document.getElementById('chat').scrollHeight;
            }, 100);
        }
        
        function hideTyping() {
            document.getElementById('typing').style.display = 'none';
        }
        
        function send() {
            console.log('Send function called');
            const input = document.getElementById('input');
            const message = input.value.trim();
            
            if (!message) {
                console.log('No message to send');
                return;
            }
            
            console.log('Sending message:', message);
            addMessage(message, true);
            input.value = '';
            showTyping();
            
            fetch('/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({message: message})
            })
            .then(response => {
                console.log('Response received:', response);
                if (!response.ok) {
                    throw new Error('Network response was not ok');
                }
                return response.json();
            })
            .then(data => {
                console.log('Data received:', data);
                hideTyping();
                setTimeout(() => {
                    addMessage(data.response);
                }, 500);
            })
            .catch(error => {
                console.error('Error:', error);
                hideTyping();
                setTimeout(() => {
                    addMessage('I\'m having trouble connecting. Please try again. 💙');
                }, 500);
            });
        }
        
        function clearChat() {
            if (confirm('Start a new session? This will clear our conversation.')) {
                fetch('/clear', {method: 'POST'})
                .then(response => response.json())
                .then(() => {
                    document.getElementById('chat').innerHTML = '';
                    setTimeout(() => {
                        addMessage('Hello! 😊 I\'m MindMate, your AI mental health companion. How are you feeling today?<br><br><span class="mood-btn" onclick="quickMsg(\'I feel anxious\')">😰 Anxious</span><span class="mood-btn" onclick="quickMsg(\'I feel sad\')">😢 Sad</span><span class="mood-btn" onclick="quickMsg(\'I feel stressed\')">😤 Stressed</span><span class="mood-btn" onclick="quickMsg(\'I feel okay\')">😊 Okay</span>');
                    }, 300);
                })
                .catch(error => {
                    console.error('Clear error:', error);
                });
            }
        }
        
        function quickMsg(text) {
            console.log('Quick message:', text);
            const input = document.getElementById('input');
            input.value = text;
            input.focus();
            setTimeout(() => {
                send();
            }, 100);
        }
        
        // Event listeners
        document.addEventListener('DOMContentLoaded', function() {
            console.log('DOM loaded');
            
            const input = document.getElementById('input');
            const sendBtn = document.querySelector('.send-btn');
            
            if (input) {
                input.addEventListener('keypress', function(e) {
                    if (e.key === 'Enter') {
                        e.preventDefault();
                        send();
                    }
                });
                console.log('Input event listener added');
            }
            
            if (sendBtn) {
                sendBtn.addEventListener('click', function(e) {
                    e.preventDefault();
                    send();
                });
                console.log('Send button event listener added');
            }
            
            // Initial message
            setTimeout(() => {
                addMessage('Hello! 😊 I\'m MindMate, your AI mental health companion. I\'m here to listen and support you through whatever you\'re feeling.<br><br><div style="margin-top: 15px;"><span class="mood-btn" onclick="quickMsg(\'I feel anxious\')">😰 Anxious</span><span class="mood-btn" onclick="quickMsg(\'I feel sad\')">😢 Sad</span><span class="mood-btn" onclick="quickMsg(\'I feel stressed\')">😤 Stressed</span><span class="mood-btn" onclick="quickMsg(\'I feel okay\')">😊 Okay</span></div><br>How are you feeling today?');
            }, 500);
        });
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
        conversations[session['session_id']] = []
    return render_template_string(HTML_TEMPLATE)

def save_conversation(session_id, user_msg, bot_response):
    """Save conversation to DynamoDB or fallback to memory"""
    try:
        if table:
            table.put_item(
                Item={
                    'session_id': session_id,
                    'timestamp': datetime.now().isoformat(),
                    'user_message': user_msg,
                    'bot_response': bot_response,
                    'ttl': int(datetime.now().timestamp()) + (30 * 24 * 60 * 60)
                }
            )
        else:
            # Fallback to memory
            if session_id not in conversations:
                conversations[session_id] = []
            conversations[session_id].append({'user': user_msg, 'bot': bot_response})
    except:
        # Fallback to memory
        if session_id not in conversations:
            conversations[session_id] = []
        conversations[session_id].append({'user': user_msg, 'bot': bot_response})

def get_conversation_history(session_id):
    """Get conversation history from DynamoDB or memory"""
    try:
        if table:
            response = table.query(
                KeyConditionExpression='session_id = :sid',
                ExpressionAttributeValues={':sid': session_id},
                ScanIndexForward=False,
                Limit=8
            )
            return response.get('Items', [])
        else:
            return conversations.get(session_id, [])
    except:
        return conversations.get(session_id, [])

@app.route('/chat', methods=['POST'])
def chat():
    try:
        user_message = request.json.get('message', '')
        session_id = session.get('session_id')
        
        if not session_id:
            session['session_id'] = str(uuid.uuid4())
            session_id = session['session_id']
        
        # Crisis detection
        crisis_words = ['suicide', 'kill myself', 'hurt myself', 'end it', 'want to die']
        if any(word in user_message.lower() for word in crisis_words):
            response = '🚨 I\'m very concerned about you. Please call KIRAN Mental Health Helpline at 1800-599-0019 (24/7, toll-free) immediately. You matter and help is available.'
            save_conversation(session_id, user_message, response)
            return jsonify({'response': response})
        
        # Get conversation history
        history = get_conversation_history(session_id)
        context = ""
        if history:
            context = "\n\nPrevious conversation:\n"
            for exchange in history[-8:] if isinstance(history, list) else reversed(history):
                user_msg = exchange.get('user_message', exchange.get('user', ''))
                bot_msg = exchange.get('bot_response', exchange.get('bot', ''))
                context += f"User: {user_msg}\nMindMate: {bot_msg}\n\n"
        
        # Enhanced prompt
        prompt = f"""
You are MindMate, a compassionate AI mental health companion with memory of our conversation. Provide detailed, empathetic support.

Guidelines:
- Remember and reference previous conversations naturally
- Provide detailed, easy-to-understand explanations
- Give specific, actionable advice with clear steps
- Validate emotions and normalize experiences
- Ask thoughtful follow-up questions
- Use encouraging language
- Provide multiple coping strategies
- Explain WHY techniques work
- Make users feel heard and supported
- For serious concerns, suggest professional help

Response Style:
- Be conversational and detailed (4-6 sentences)
- Break down advice into simple steps
- Use examples when helpful
- Acknowledge their courage in sharing
- End with supportive questions or encouragement

{context}

Current message: "{user_message}"

Respond with detailed empathy and practical guidance:"""
        
        # Generate response
        response = model.generate_content(prompt)
        ai_response = response.text.strip()
        
        # Save to history
        save_conversation(session_id, user_message, ai_response)
        
        return jsonify({'response': ai_response})
        
    except Exception as e:
        return jsonify({'response': 'I\'m experiencing technical difficulties but I\'m still here for you. 💙 Can you tell me more about what\'s on your mind?'})

@app.route('/clear', methods=['POST'])
def clear_session():
    session['session_id'] = str(uuid.uuid4())
    return jsonify({'status': 'cleared'})

@app.route('/health')
def health():
    return jsonify({'status': 'healthy', 'service': 'mindmate-aws'})

if __name__ == '__main__':
    app.run(debug=True, port=8080)