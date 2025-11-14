from flask import Flask, jsonify, request, session, render_template_string
import os
import google.generativeai as genai
from datetime import datetime
import uuid
import time
import json

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'mindmate_secret_key_2024')

# Configure Gemini API
genai.configure(api_key=os.environ.get('GEMINI_API_KEY', "AIzaSyB4pooEA4-z93UNGKqrA_UACqP8ADYSAIU"))
model = genai.GenerativeModel('gemini-1.5-flash')

# In-memory session storage (use Redis/database in production)
session_conversations = {}

# Mental health knowledge base for RAG
MENTAL_HEALTH_KB = {
    "anxiety": {
        "techniques": ["deep breathing", "grounding exercises", "progressive muscle relaxation", "mindfulness"],
        "tips": "Focus on what you can control, practice 4-7-8 breathing, use 5-4-3-2-1 grounding technique"
    },
    "depression": {
        "techniques": ["behavioral activation", "self-compassion", "routine building", "social connection"],
        "tips": "Start with small achievable goals, maintain sleep schedule, engage in physical activity"
    },
    "stress": {
        "techniques": ["time management", "boundary setting", "relaxation techniques", "problem-solving"],
        "tips": "Prioritize tasks, take regular breaks, practice saying no, delegate when possible"
    },
    "workplace": {
        "techniques": ["communication skills", "conflict resolution", "stress management", "work-life balance"],
        "tips": "Set clear boundaries, communicate assertively, take lunch breaks, separate work and personal time"
    }
}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🧠 MindMate - AI Mental Health Companion</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        body {
            font-family: 'Inter', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
            animation: gradientShift 15s ease-in-out infinite;
        }
        
        @keyframes gradientShift {
            0%, 100% { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
            33% { background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); }
            66% { background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); }
        }
        
        .container {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(20px);
            border-radius: 24px;
            box-shadow: 0 32px 64px rgba(0, 0, 0, 0.15);
            width: 100%;
            max-width: 900px;
            height: 85vh;
            display: flex;
            flex-direction: column;
            overflow: hidden;
            animation: slideIn 0.8s cubic-bezier(0.25, 0.46, 0.45, 0.94);
            border: 1px solid rgba(255, 255, 255, 0.2);
        }
        
        @keyframes slideIn {
            from { opacity: 0; transform: translateY(40px) scale(0.95); }
            to { opacity: 1; transform: translateY(0) scale(1); }
        }
        
        .header {
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            color: white;
            padding: 24px;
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
            animation: headerFloat 8s ease-in-out infinite;
        }
        
        @keyframes headerFloat {
            0%, 100% { transform: translateY(0px) rotate(0deg); }
            50% { transform: translateY(-20px) rotate(180deg); }
        }
        
        .header h1 {
            font-size: 2.2em;
            font-weight: 700;
            margin-bottom: 8px;
            position: relative;
            z-index: 1;
            text-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        }
        
        .header p {
            font-size: 1em;
            opacity: 0.9;
            position: relative;
            z-index: 1;
            font-weight: 400;
        }
        
        .brain-icon {
            font-size: 2.5em;
            animation: brainPulse 3s infinite;
            display: inline-block;
            margin-right: 12px;
            filter: drop-shadow(0 4px 8px rgba(0, 0, 0, 0.1));
        }
        
        @keyframes brainPulse {
            0% { transform: scale(1) rotate(0deg); }
            25% { transform: scale(1.05) rotate(2deg); }
            50% { transform: scale(1.1) rotate(0deg); }
            75% { transform: scale(1.05) rotate(-2deg); }
            100% { transform: scale(1) rotate(0deg); }
        }
        
        #chat {
            flex: 1;
            overflow-y: auto;
            padding: 24px;
            background: linear-gradient(to bottom, #f8f9ff, #ffffff);
            scroll-behavior: smooth;
        }
        
        .message {
            margin: 16px 0;
            animation: messageSlide 0.5s ease-out;
        }
        
        @keyframes messageSlide {
            from { opacity: 0; transform: translateX(-20px) scale(0.95); }
            to { opacity: 1; transform: translateX(0) scale(1); }
        }
        
        .user-msg {
            display: flex;
            justify-content: flex-end;
        }
        
        .user-msg .msg-content {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 16px 20px;
            border-radius: 20px 20px 6px 20px;
            max-width: 75%;
            box-shadow: 0 6px 20px rgba(102, 126, 234, 0.3);
            font-weight: 500;
            line-height: 1.5;
        }
        
        .bot-msg {
            display: flex;
            align-items: flex-start;
            gap: 12px;
        }
        
        .bot-avatar {
            width: 44px;
            height: 44px;
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 1.3em;
            flex-shrink: 0;
            animation: avatarBounce 2s infinite;
            box-shadow: 0 4px 12px rgba(79, 172, 254, 0.3);
        }
        
        @keyframes avatarBounce {
            0%, 20%, 50%, 80%, 100% { transform: translateY(0); }
            40% { transform: translateY(-6px); }
            60% { transform: translateY(-3px); }
        }
        
        .bot-msg .msg-content {
            background: linear-gradient(135deg, #e8f4fd 0%, #fef7f0 100%);
            color: #2c3e50;
            padding: 16px 20px;
            border-radius: 6px 20px 20px 20px;
            max-width: 75%;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
            line-height: 1.6;
            font-weight: 400;
        }
        
        .input-area {
            padding: 24px;
            background: rgba(255, 255, 255, 0.9);
            border-top: 1px solid rgba(0, 0, 0, 0.06);
            display: flex;
            gap: 12px;
            align-items: center;
            backdrop-filter: blur(10px);
        }
        
        #input {
            flex: 1;
            padding: 16px 20px;
            border: 2px solid #e1e8ed;
            border-radius: 24px;
            font-size: 16px;
            outline: none;
            transition: all 0.3s ease;
            background: rgba(248, 250, 255, 0.8);
            font-family: inherit;
        }
        
        #input:focus {
            border-color: #4facfe;
            background: white;
            box-shadow: 0 0 0 4px rgba(79, 172, 254, 0.1);
            transform: translateY(-1px);
        }
        
        .btn {
            padding: 16px 24px;
            border: none;
            border-radius: 24px;
            cursor: pointer;
            font-size: 15px;
            font-weight: 600;
            transition: all 0.3s ease;
            display: flex;
            align-items: center;
            gap: 8px;
            font-family: inherit;
        }
        
        .send-btn {
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            color: white;
            box-shadow: 0 6px 20px rgba(79, 172, 254, 0.3);
        }
        
        .send-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(79, 172, 254, 0.4);
        }
        
        .clear-btn {
            background: linear-gradient(135deg, #ff6b6b 0%, #ffa500 100%);
            color: white;
            box-shadow: 0 6px 20px rgba(255, 107, 107, 0.3);
        }
        
        .clear-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(255, 107, 107, 0.4);
        }
        
        .typing-indicator {
            display: none;
            align-items: center;
            gap: 12px;
            padding: 16px 24px;
            animation: fadeIn 0.3s ease;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }
        
        .typing-dots {
            display: flex;
            gap: 4px;
        }
        
        .typing-dots span {
            width: 10px;
            height: 10px;
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            border-radius: 50%;
            animation: typingDots 1.4s infinite;
        }
        
        .typing-dots span:nth-child(2) { animation-delay: 0.2s; }
        .typing-dots span:nth-child(3) { animation-delay: 0.4s; }
        
        @keyframes typingDots {
            0%, 60%, 100% { transform: translateY(0) scale(1); }
            30% { transform: translateY(-12px) scale(1.1); }
        }
        
        .mood-suggestions {
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
            margin: 12px 0;
        }
        
        .mood-btn {
            padding: 8px 16px;
            background: rgba(79, 172, 254, 0.1);
            border: 1.5px solid #4facfe;
            border-radius: 20px;
            cursor: pointer;
            font-size: 13px;
            font-weight: 500;
            transition: all 0.3s ease;
            color: #4facfe;
        }
        
        .mood-btn:hover {
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            color: white;
            transform: translateY(-2px);
            box-shadow: 0 6px 16px rgba(79, 172, 254, 0.3);
        }
        
        #chat::-webkit-scrollbar { width: 6px; }
        #chat::-webkit-scrollbar-track { background: rgba(0, 0, 0, 0.05); border-radius: 10px; }
        #chat::-webkit-scrollbar-thumb { background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); border-radius: 10px; }
        
        @media (max-width: 768px) {
            .container { height: 95vh; margin: 10px; border-radius: 16px; }
            .header h1 { font-size: 1.8em; }
            .brain-icon { font-size: 2em; }
            .input-area { flex-direction: column; gap: 8px; }
            .btn { width: 100%; justify-content: center; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1><span class="brain-icon">🧠</span>MindMate</h1>
            <p>Your AI Mental Health Companion with Memory & RAG Support</p>
        </div>
        
        <div id="chat"></div>
        
        <div class="typing-indicator" id="typingIndicator">
            <div class="bot-avatar">🤖</div>
            <div class="typing-dots">
                <span></span><span></span><span></span>
            </div>
            <span>MindMate is thinking...</span>
        </div>
        
        <div class="input-area">
            <input type="text" id="input" placeholder="Share what's on your mind... I'm here to listen 💙">
            <button class="btn send-btn" id="sendBtn">
                <i>📤</i> Send
            </button>
            <button class="btn clear-btn" id="clearBtn">
                <i>🔄</i> New
            </button>
        </div>
    </div>
    
    <script>
        let isTyping = false;
        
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
            setTimeout(() => chat.scrollTop = chat.scrollHeight, 100);
        }
        
        function showTyping() {
            if (isTyping) return;
            isTyping = true;
            document.getElementById('typingIndicator').style.display = 'flex';
            setTimeout(() => {
                document.getElementById('chat').scrollTop = document.getElementById('chat').scrollHeight;
            }, 100);
        }
        
        function hideTyping() {
            isTyping = false;
            document.getElementById('typingIndicator').style.display = 'none';
        }
        
        async function sendMessage() {
            const input = document.getElementById('input');
            const message = input.value.trim();
            
            if (!message || isTyping) return;
            
            addMessage(message, true);
            input.value = '';
            showTyping();
            
            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message: message })
                });
                
                const data = await response.json();
                hideTyping();
                
                setTimeout(() => {
                    addMessage(data.response);
                }, 500);
                
            } catch (error) {
                console.error('Error:', error);
                hideTyping();
                setTimeout(() => {
                    addMessage('I\'m having trouble connecting right now, but I\'m still here for you. Please try again. 💙');
                }, 500);
            }
        }
        
        async function clearChat() {
            if (!confirm('Start a new session? This will clear our conversation history.')) return;
            
            try {
                await fetch('/clear_session', { method: 'POST' });
                document.getElementById('chat').innerHTML = '';
                setTimeout(() => {
                    addMessage('Hello! 😊 I\'m MindMate, your AI mental health companion with advanced memory and knowledge support. I\'m here to listen and help you through whatever you\'re experiencing.<br><br><div class="mood-suggestions"><span class="mood-btn" onclick="quickResponse(\'I feel anxious\')">😰 Anxious</span><span class="mood-btn" onclick="quickResponse(\'I feel sad\')">😢 Sad</span><span class="mood-btn" onclick="quickResponse(\'I feel stressed\')">😤 Stressed</span><span class="mood-btn" onclick="quickResponse(\'I feel lonely\')">😔 Lonely</span><span class="mood-btn" onclick="quickResponse(\'I\'m doing okay\')">😊 Okay</span></div><br>How are you feeling today?');
                }, 300);
            } catch (error) {
                console.error('Clear error:', error);
            }
        }
        
        function quickResponse(text) {
            document.getElementById('input').value = text;
            setTimeout(sendMessage, 100);
        }
        
        // Event listeners
        document.getElementById('input').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') sendMessage();
        });
        
        document.getElementById('sendBtn').addEventListener('click', sendMessage);
        document.getElementById('clearBtn').addEventListener('click', clearChat);
        
        // Initial message
        setTimeout(() => {
            addMessage('Hello! 😊 I\'m MindMate, your AI mental health companion with advanced memory and knowledge support. I\'m here to listen and help you through whatever you\'re experiencing.<br><br><div class="mood-suggestions"><span class="mood-btn" onclick="quickResponse(\'I feel anxious\')">😰 Anxious</span><span class="mood-btn" onclick="quickResponse(\'I feel sad\')">😢 Sad</span><span class="mood-btn" onclick="quickResponse(\'I feel stressed\')">😤 Stressed</span><span class="mood-btn" onclick="quickResponse(\'I feel lonely\')">😔 Lonely</span><span class="mood-btn" onclick="quickResponse(\'I\'m doing okay\')">😊 Okay</span></div><br>How are you feeling today?');
        }, 800);
    </script>
</body>
</html>
"""

def get_relevant_knowledge(user_message):
    """RAG function to retrieve relevant mental health knowledge"""
    message_lower = user_message.lower()
    relevant_info = []
    
    for topic, info in MENTAL_HEALTH_KB.items():
        if topic in message_lower or any(technique in message_lower for technique in info["techniques"]):
            relevant_info.append(f"{topic.title()} techniques: {info['tips']}")
    
    return "\n".join(relevant_info) if relevant_info else ""

@app.route('/')
def home():
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
        session_conversations[session['session_id']] = []
    
    response = app.make_response(render_template_string(HTML_TEMPLATE))
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

@app.route('/chat', methods=['POST'])
def chat():
    try:
        user_message = request.json.get('message', '')
        session_id = session.get('session_id')
        
        if not session_id:
            session['session_id'] = str(uuid.uuid4())
            session_id = session['session_id']
            session_conversations[session_id] = []
        
        # Crisis detection
        crisis_keywords = ['suicide', 'kill myself', 'hurt myself', 'end it', 'want to die', 'no point living']
        if any(word in user_message.lower() for word in crisis_keywords):
            crisis_response = '🚨 I\'m very concerned about you. Please reach out for immediate help: KIRAN Mental Health Helpline at 1800-599-0019 (24/7, toll-free). You matter and help is available.'
            session_conversations[session_id].append({'user': user_message, 'bot': crisis_response, 'timestamp': datetime.now().isoformat()})
            return jsonify({'response': crisis_response})
        
        # Get conversation history
        conversation_history = session_conversations.get(session_id, [])
        
        # RAG: Get relevant knowledge
        relevant_knowledge = get_relevant_knowledge(user_message)
        
        # Build context
        context = ""
        if conversation_history:
            context = "\n\nPrevious conversation context:\n"
            for exchange in conversation_history[-8:]:
                context += f"User: {exchange['user']}\nMindMate: {exchange['bot']}\n\n"
        
        if relevant_knowledge:
            context += f"\n\nRelevant mental health knowledge:\n{relevant_knowledge}\n"
        
        # Enhanced prompt with RAG
        prompt = f"""
You are MindMate, a highly empathetic AI mental health companion with perfect memory and access to mental health knowledge base. You provide detailed, evidence-based support.

Core Guidelines:
- Use conversation history to provide personalized responses
- Incorporate relevant mental health techniques from your knowledge base
- Provide detailed, actionable advice with clear steps
- Validate emotions and normalize experiences
- Ask thoughtful follow-up questions
- Use encouraging language and appropriate emojis sparingly
- Explain WHY techniques work (psychology behind them)
- Make users feel heard, understood, and supported
- For serious concerns, suggest professional help

Response Style:
- Be conversational and detailed (4-6 sentences)
- Break down advice into simple, manageable steps
- Use examples and analogies when helpful
- Reference previous conversations naturally
- End with supportive questions or encouragement

{context}

Current user message: "{user_message}"

Respond as MindMate with detailed empathy, evidence-based guidance, and genuine care:"""
        
        # Generate response
        response = model.generate_content(prompt)
        ai_response = response.text.strip()
        
        # Save to conversation history
        session_conversations[session_id].append({
            'user': user_message, 
            'bot': ai_response, 
            'timestamp': datetime.now().isoformat()
        })
        
        # Keep last 40 exchanges
        if len(session_conversations[session_id]) > 40:
            session_conversations[session_id] = session_conversations[session_id][-40:]
        
        return jsonify({'response': ai_response})
        
    except Exception as e:
        print(f"Error: {e}")
        fallback_response = 'I\'m experiencing some technical difficulties right now, but please know that I\'m still here for you. 💙 Your feelings and experiences matter to me. Can you tell me more about what\'s on your mind?'
        return jsonify({'response': fallback_response})

@app.route('/clear_session', methods=['POST'])
def clear_session():
    session_id = session.get('session_id')
    if session_id and session_id in session_conversations:
        session_conversations[session_id] = []
    return jsonify({'status': 'cleared'})

@app.route('/health')
def health():
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"Starting MindMate on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=True)