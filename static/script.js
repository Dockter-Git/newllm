// MindMate JavaScript with Advanced Animations

function addMessage(content, isUser = false) {
    const chat = document.getElementById('chat');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message ' + (isUser ? 'user-msg' : 'bot-msg');
    
    if (isUser) {
        messageDiv.innerHTML = `<div class="msg-content">${content}</div>`;
    } else {
        messageDiv.innerHTML = `
            <div class="bot-avatar">🤖</div>
            <div class="msg-content">${content}</div>
        `;
    }
    
    chat.appendChild(messageDiv);
    
    // Smooth scroll with animation
    setTimeout(() => {
        chat.scrollTop = chat.scrollHeight;
    }, 100);
}

function showTyping() {
    const indicator = document.getElementById('typingIndicator');
    indicator.style.display = 'flex';
    
    // Animate typing indicator
    setTimeout(() => {
        document.getElementById('chat').scrollTop = document.getElementById('chat').scrollHeight;
    }, 100);
}

function hideTyping() {
    const indicator = document.getElementById('typingIndicator');
    indicator.style.display = 'none';
}

function send() {
    const input = document.getElementById('input');
    const message = input.value.trim();
    if (!message) return;
    
    // Add user message with animation
    addMessage(message, true);
    input.value = '';
    
    // Show typing indicator
    showTyping();
    
    // Add button click animation
    const sendBtn = document.querySelector('.send-btn');
    sendBtn.style.transform = 'scale(0.95)';
    setTimeout(() => {
        sendBtn.style.transform = '';
    }, 150);
    
    fetch('/chat', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({message: message})
    })
    .then(r => r.json())
    .then(data => {
        hideTyping();
        // Add slight delay for more natural conversation flow
        setTimeout(() => {
            addMessage(data.response);
        }, 500);
    })
    .catch(err => {
        hideTyping();
        setTimeout(() => {
            addMessage('I\'m having trouble connecting right now, but I\'m still here for you. Please try again. 💙');
        }, 500);
    });
}

function clearChat() {
    if (confirm('🔄 Start a new session? This will clear our conversation history but I\'ll still be here to support you.')) {
        // Add clear animation
        const chat = document.getElementById('chat');
        chat.style.opacity = '0.5';
        
        fetch('/clear_session', {method: 'POST'})
        .then(() => {
            chat.innerHTML = '';
            chat.style.opacity = '1';
            
            // Add welcome message with delay
            setTimeout(() => {
                addMessage(`Hello! 😊 I'm MindMate v2.0, your AI mental health companion. I'm here to listen, support, and help you navigate through whatever you're feeling.<br><br>
                           <div class="mood-suggestions">
                               <div class="mood-btn" onclick="quickResponse('I\'m feeling anxious')">😰 Anxious</div>
                               <div class="mood-btn" onclick="quickResponse('I\'m feeling sad')">😢 Sad</div>
                               <div class="mood-btn" onclick="quickResponse('I\'m stressed about work')">😤 Stressed</div>
                               <div class="mood-btn" onclick="quickResponse('I\'m feeling lonely')">😔 Lonely</div>
                               <div class="mood-btn" onclick="quickResponse('I\'m doing okay')">😊 Okay</div>
                           </div>
                           <br>How are you feeling today?`);
            }, 300);
        });
    }
}

function quickResponse(text) {
    const input = document.getElementById('input');
    input.value = text;
    
    // Add quick response animation
    input.style.background = 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)';
    input.style.color = 'white';
    
    setTimeout(() => {
        input.style.background = '';
        input.style.color = '';
        send();
    }, 300);
}

// Enhanced input handling
document.addEventListener('DOMContentLoaded', function() {
    const input = document.getElementById('input');
    
    // Add input focus animations
    input.addEventListener('focus', function() {
        this.parentElement.style.transform = 'translateY(-2px)';
    });
    
    input.addEventListener('blur', function() {
        this.parentElement.style.transform = '';
    });
    
    // Add enter key animation
    input.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            e.preventDefault();
            send();
        }
    });
    
    // Add typing animation to input
    input.addEventListener('input', function() {
        if (this.value.length > 0) {
            this.style.borderColor = '#4facfe';
        } else {
            this.style.borderColor = '#e0e7ff';
        }
    });
    
    console.log('🧠 MindMate v2.0 Advanced UI Loaded Successfully!');
    
    // Initial greeting with staggered animation
    setTimeout(() => {
        addMessage(`Hello! 😊 I'm MindMate v2.0, your AI mental health companion. I'm here to listen, support, and help you navigate through whatever you're feeling.<br><br>
                   <div class="mood-suggestions">
                       <div class="mood-btn" onclick="quickResponse('I\'m feeling anxious')">😰 Anxious</div>
                       <div class="mood-btn" onclick="quickResponse('I\'m feeling sad')">😢 Sad</div>
                       <div class="mood-btn" onclick="quickResponse('I\'m stressed about work')">😤 Stressed</div>
                       <div class="mood-btn" onclick="quickResponse('I\'m feeling lonely')">😔 Lonely</div>
                       <div class="mood-btn" onclick="quickResponse('I\'m doing okay')">😊 Okay</div>
                   </div>
                   <br>How are you feeling today?`);
    }, 500);
});

// Add particle effect for background (optional)
function createParticles() {
    const container = document.querySelector('.container');
    
    for (let i = 0; i < 5; i++) {
        const particle = document.createElement('div');
        particle.style.position = 'absolute';
        particle.style.width = '4px';
        particle.style.height = '4px';
        particle.style.background = 'rgba(79, 172, 254, 0.3)';
        particle.style.borderRadius = '50%';
        particle.style.pointerEvents = 'none';
        particle.style.animation = `float ${3 + Math.random() * 4}s ease-in-out infinite`;
        particle.style.left = Math.random() * 100 + '%';
        particle.style.top = Math.random() * 100 + '%';
        
        container.appendChild(particle);
    }
}

// Initialize particles after page load
setTimeout(createParticles, 1000);