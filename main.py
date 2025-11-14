from flask import Flask, jsonify, request, session, render_template
import os
import google.generativeai as genai
from datetime import datetime
import uuid
import time

app = Flask(__name__)
app.secret_key = 'mindmate_secret_key_2024'

# Configure Gemini API
genai.configure(api_key="AIzaSyB4pooEA4-z93UNGKqrA_UACqP8ADYSAIU")
model = genai.GenerativeModel('gemini-1.5-flash')

# In-memory session storage
session_conversations = {}

@app.route('/')
def home():
    # Initialize session if not exists
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
        session_conversations[session['session_id']] = []
    
    # Cache busting
    cache_buster = str(int(time.time()))
    
    response = app.make_response(render_template('index.html', cache_buster=cache_buster))
    
    # Prevent caching
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    response.headers['Last-Modified'] = 'Thu, 01 Jan 1970 00:00:00 GMT'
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
        
        # Crisis detection (priority override)
        crisis_keywords = ['suicide', 'kill myself', 'hurt myself', 'end it', 'want to die', 'no point living']
        if any(word in user_message.lower() for word in crisis_keywords):
            crisis_response = '🚨 I\'m very concerned about you. Please reach out for immediate help: KIRAN Mental Health Helpline at 1800-599-0019 (24/7, toll-free). You matter and help is available.'
            # Still save to conversation history
            session_conversations[session_id].append({'user': user_message, 'bot': crisis_response, 'timestamp': datetime.now().isoformat()})
            return jsonify({'response': crisis_response})
        
        # Get conversation history
        conversation_history = session_conversations.get(session_id, [])
        
        # Build context from recent conversation (last 10 exchanges)
        context = ""
        if conversation_history:
            context = "\n\nPrevious conversation context:\n"
            for exchange in conversation_history[-10:]:
                context += f"User: {exchange['user']}\nMindMate: {exchange['bot']}\n\n"
        
        # Create enhanced prompt with memory
        prompt = f"""
You are MindMate, a highly empathetic and knowledgeable AI mental health companion with perfect memory of our conversation. You provide detailed, thoughtful, and personalized support.

Core Personality & Guidelines:
- You are warm, caring, patient, and genuinely interested in helping
- Remember and reference previous conversations naturally and meaningfully
- Provide detailed explanations that are easy to understand
- Give specific, actionable advice with clear step-by-step guidance
- Validate emotions and normalize their experiences
- Ask thoughtful follow-up questions to understand deeper
- Use encouraging language and appropriate emojis sparingly
- Provide multiple coping strategies and let them choose what resonates
- Explain WHY certain techniques work (the psychology behind them)
- Make users feel heard, understood, and supported
- For serious concerns, gently suggest professional help while still being supportive

Response Style:
- Be conversational and detailed (4-6 sentences typically)
- Break down complex advice into simple, manageable steps
- Use examples and analogies when helpful
- Acknowledge their courage in sharing
- End with supportive questions or gentle encouragement

Special Situations:
- Workplace stress: Offer boundary-setting, communication strategies, stress management
- Relationship issues: Provide communication tips, perspective, emotional regulation
- Anxiety: Explain grounding techniques, breathing exercises, cognitive strategies
- Depression: Focus on small achievable steps, self-compassion, routine building
- General sadness: Validate feelings, explore causes gently, suggest mood-lifting activities

{context}

Current user message: "{user_message}"

Respond as MindMate with detailed empathy, practical guidance, and genuine care:"""
        
        # Generate response using Gemini
        response = model.generate_content(prompt)
        ai_response = response.text.strip()
        
        # Save to conversation history
        session_conversations[session_id].append({
            'user': user_message, 
            'bot': ai_response, 
            'timestamp': datetime.now().isoformat()
        })
        
        # Keep only last 50 exchanges to manage memory
        if len(session_conversations[session_id]) > 50:
            session_conversations[session_id] = session_conversations[session_id][-50:]
        
        return jsonify({'response': ai_response})
        
    except Exception as e:
        fallback_response = 'I\'m experiencing some technical difficulties right now, but please know that I\'m still here for you. 💙 Your feelings and experiences matter to me. Can you tell me more about what\'s on your mind? Sometimes just talking through things can help, even when technology isn\'t perfect.'
        return jsonify({'response': fallback_response})

@app.route('/clear_session', methods=['POST'])
def clear_session():
    session_id = session.get('session_id')
    if session_id and session_id in session_conversations:
        session_conversations[session_id] = []
    return jsonify({'status': 'cleared'})

@app.route('/refresh')
def force_refresh():
    """Force refresh route to clear cache"""
    from flask import redirect
    response = redirect('/')
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

@app.route('/health')
def health():
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)), debug=True)