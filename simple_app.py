from flask import Flask, request, jsonify, render_template_string
import google.generativeai as genai

app = Flask(__name__)

# Configure Gemini API
genai.configure(api_key="AIzaSyB4pooEA4-z93UNGKqrA_UACqP8ADYSAIU")
model = genai.GenerativeModel('gemini-1.5-flash')

HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>MindMate</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; background: #f0f0f0; }
        .container { background: white; border-radius: 10px; padding: 20px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .header { text-align: center; color: #333; margin-bottom: 20px; }
        #chat { height: 400px; border: 1px solid #ddd; padding: 10px; overflow-y: scroll; margin-bottom: 20px; background: #fafafa; }
        .user { text-align: right; margin: 10px 0; }
        .bot { text-align: left; margin: 10px 0; }
        .user-msg { background: #007bff; color: white; padding: 8px 12px; border-radius: 15px; display: inline-block; max-width: 70%; }
        .bot-msg { background: #e9ecef; color: #333; padding: 8px 12px; border-radius: 15px; display: inline-block; max-width: 70%; }
        .input-area { display: flex; gap: 10px; }
        #messageInput { flex: 1; padding: 10px; border: 1px solid #ddd; border-radius: 5px; }
        button { padding: 10px 20px; background: #007bff; color: white; border: none; border-radius: 5px; cursor: pointer; }
        button:hover { background: #0056b3; }
        .loading { color: #666; font-style: italic; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🧠 MindMate - AI Mental Health Companion</h1>
            <p>I'm here to listen and support you</p>
        </div>
        
        <div id="chat">
            <div class="bot">
                <div class="bot-msg">Hello! I'm MindMate. How are you feeling today?</div>
            </div>
        </div>
        
        <div class="input-area">
            <input type="text" id="messageInput" placeholder="Type your message here..." />
            <button onclick="sendMessage()">Send</button>
            <button onclick="clearChat()">Clear</button>
        </div>
    </div>

    <script>
        function addMessage(message, isUser) {
            const chat = document.getElementById('chat');
            const div = document.createElement('div');
            div.className = isUser ? 'user' : 'bot';
            div.innerHTML = '<div class="' + (isUser ? 'user-msg' : 'bot-msg') + '">' + message + '</div>';
            chat.appendChild(div);
            chat.scrollTop = chat.scrollHeight;
        }

        function sendMessage() {
            const input = document.getElementById('messageInput');
            const message = input.value.trim();
            
            if (!message) return;
            
            // Add user message
            addMessage(message, true);
            input.value = '';
            
            // Show loading
            addMessage('Thinking...', false);
            
            // Send to server
            fetch('/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({message: message})
            })
            .then(response => response.json())
            .then(data => {
                // Remove loading message
                const chat = document.getElementById('chat');
                chat.removeChild(chat.lastChild);
                
                // Add bot response
                addMessage(data.response, false);
            })
            .catch(error => {
                console.error('Error:', error);
                // Remove loading message
                const chat = document.getElementById('chat');
                chat.removeChild(chat.lastChild);
                
                addMessage('Sorry, I had trouble processing that. Please try again.', false);
            });
        }

        function clearChat() {
            document.getElementById('chat').innerHTML = '<div class="bot"><div class="bot-msg">Hello! I\'m MindMate. How are you feeling today?</div></div>';
        }

        // Enter key support
        document.getElementById('messageInput').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                sendMessage();
            }
        });
    </script>
</body>
</html>
'''

@app.route('/')
def home():
    return render_template_string(HTML)

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_message = data.get('message', '')
        
        # Create prompt for mental health support
        prompt = f"""
You are MindMate, a compassionate AI mental health companion. Respond to the user with empathy and helpful guidance.

Guidelines:
- Be warm, supportive, and understanding
- Provide practical advice when appropriate
- Ask follow-up questions to understand better
- Keep responses conversational (2-4 sentences)
- If serious mental health concerns, suggest professional help

User message: "{user_message}"

Respond as MindMate:"""
        
        # Generate response
        response = model.generate_content(prompt)
        ai_response = response.text.strip()
        
        return jsonify({'response': ai_response})
        
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'response': 'I\'m having some technical difficulties. Can you please try again?'})

if __name__ == '__main__':
    print("Starting MindMate on http://localhost:5000")
    app.run(debug=True, port=5000)