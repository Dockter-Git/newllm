# MindMate Deployment Guide

## Features
- ✅ Beautiful, responsive UI with animations
- ✅ Session-based memory for personalized conversations
- ✅ RAG (Retrieval-Augmented Generation) with mental health knowledge base
- ✅ Crisis detection and emergency resources
- ✅ Production-ready with proper error handling
- ✅ Mobile-friendly design
- ✅ Real-time typing indicators
- ✅ Mood-based quick responses

## Local Development
```bash
# Install dependencies
pip install -r requirements_final.txt

# Run the application
python mindmate_app.py

# Access at http://localhost:8080
```

## Google Cloud Deployment
```bash
# Deploy to App Engine
gcloud app deploy app.yaml

# View logs
gcloud app logs tail -s default
```

## Docker Deployment
```bash
# Build image
docker build -t mindmate .

# Run container
docker run -p 8080:8080 -e GEMINI_API_KEY="your_api_key" mindmate
```

## Environment Variables
- `GEMINI_API_KEY`: Your Google Gemini API key
- `SECRET_KEY`: Flask session secret key
- `PORT`: Application port (default: 8080)

## Production Considerations
- Replace in-memory storage with Redis/database for scalability
- Add rate limiting for API calls
- Implement user authentication if needed
- Add logging and monitoring
- Use HTTPS in production
- Consider adding backup/restore for conversations

## API Endpoints
- `GET /`: Main application interface
- `POST /chat`: Send message and get AI response
- `POST /clear_session`: Clear conversation history
- `GET /health`: Health check endpoint