from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import json
import requests
import logging
import re
from datetime import datetime

app = Flask(__name__)

# Configure CORS to allow all origins for development
# Explicitly allow Content-Type headers for JSON requests
CORS(app, resources={r"/*": {"origins": "*"}}, allow_headers=["Content-Type"])

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load your website data
try:
    with open("data.json") as f:
        data = json.load(f)
    logger.info("Successfully loaded data.json")
except Exception as e:
    logger.error(f"Failed to load data.json: {e}")
    data = {}

# Enhanced keyword matching with synonyms and patterns
KEYWORD_PATTERNS = {
    "services": [
        r"\b(services?|offer|provid|help|do)\b",
        r"\b(what|which)\s+(can|does)\s+you\s+(offer|provide|do)\b",
        r"\b(what|which)\s+(services?|products?)\b"
    ],
    "price": [
        r"\b(price|cost|rate|fee|charges?|budget)\b",
        r"\b(how\s+much|cost|spend)\b",
        r"\b(expens|cheap|afford)\b"
    ],
    "location": [
        r"\b(location|where|based|from|office)\b",
        r"\b(are\s+you\s+in|based\s+in|located)\b"
    ],
    "contact": [
        r"\b(contact|reach|email|phone|call|message)\b",
        r"\b(get\s+in\s+touch|connect|talk)\b"
    ],
    "hours": [
        r"\b(hour|time|open|close|available|work)\b",
        r"\b(when|what\s+time)\b"
    ],
    "support": [
        r"\b(support|help|assist|trouble|issue|problem)\b",
        r"\b(can\s+you\s+help|need\s+help|having\s+trouble)\b"
    ]
}

# Default responses for common queries
DEFAULT_RESPONSES = {
    "greeting": "Hello! How can I help you today?",
    "thanks": "You're welcome! Is there anything else I can help you with?",
    "goodbye": "Goodbye! Have a great day!",
    "unknown": "I'm not sure about that. Let me check with our team and get back to you.",
    "error": "I'm having trouble connecting right now. Please try again in a moment."
}

# Conversation context to track user intent
conversation_context = {}

def normalize_text(text):
    """Normalize text for better matching"""
    return re.sub(r'[^\w\s]', '', text.lower().strip())

def extract_keywords(message):
    """Extract relevant keywords from user message"""
    normalized_msg = normalize_text(message)
    found_keywords = []
    
    for category, patterns in KEYWORD_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, normalized_msg):
                found_keywords.append(category)
                break
    
    return found_keywords

def get_contextual_response(message, user_id="default"):
    """Get response based on conversation context and keywords"""
    normalized_msg = normalize_text(message)
    
    # Initialize user context if not exists
    if user_id not in conversation_context:
        conversation_context[user_id] = {
            "last_keywords": [],
            "conversation_history": [],
            "current_topic": None
        }
    
    user_context = conversation_context[user_id]
    
    # Check for greeting patterns
    if re.search(r'\b(hi|hello|hey|greetings?|good\s+(morning|afternoon|evening))\b', normalized_msg):
        return DEFAULT_RESPONSES["greeting"]
    
    # Check for thanks patterns
    if re.search(r'\b(thank|thanks|appreciat)\b', normalized_msg):
        return DEFAULT_RESPONSES["thanks"]
    
    # Check for goodbye patterns
    if re.search(r'\b(bye|goodbye|see\s+you|later)\b', normalized_msg):
        return DEFAULT_RESPONSES["goodbye"]
    
    # Extract keywords from message
    keywords = extract_keywords(message)
    
    # Update conversation context
    user_context["last_keywords"] = keywords
    user_context["conversation_history"].append({
        "message": message,
        "keywords": keywords,
        "timestamp": datetime.now().isoformat()
    })
    
    # Keep only last 5 messages in history
    if len(user_context["conversation_history"]) > 5:
        user_context["conversation_history"].pop(0)
    
    # Try to find matching data using specific logic for complex JSON
    # This maps keywords to the specific structure of the new data.json
    for keyword in keywords:
        # Handle 'services' keyword
        if keyword == "services":
            user_context["current_topic"] = keyword
            services_list = data.get("services_page", {}).get("main_services", [])
            if services_list:
                response = "Here are our main services:\n"
                for s in services_list:
                    response += f"• {s['name']}: {s['description']}\n"
                return response

        # Handle 'price' keyword
        elif keyword == "price":
            user_context["current_topic"] = keyword
            packages = data.get("pricing_page", {}).get("packages", [])
            if packages:
                response = "Here are our pricing packages:\n"
                for p in packages:
                    response += f"• {p['name']}: {p['price']}\n"
                return response

        # Handle 'location' keyword
        elif keyword == "location":
            user_context["current_topic"] = keyword
            hq = data.get("company_info", {}).get("headquarters", "India")
            return f"We are headquartered in {hq}."

        # Handle 'contact' keyword
        elif keyword == "contact":
            user_context["current_topic"] = keyword
            cta = data.get("contact_page", {}).get("cta", "Contact us")
            return f"{cta}. You can reach us via our website: {data.get('website', '')}"

        # Handle 'support' or general 'about'
        elif keyword == "support" or keyword == "about":
             user_context["current_topic"] = keyword
             desc = data.get("home_page", {}).get("description", "")
             return f"{data.get('company_info', {}).get('name', 'We')} - {desc}"

        # Fallback for simple keys if they exist
        elif keyword in data and isinstance(data[keyword], str):
             return data[keyword]
    
    # If no keywords found, check if user is asking about previous topic
    if user_context["current_topic"] and user_context["current_topic"] in data:
        if re.search(r'\b(more|details|info|about|regarding)\b', normalized_msg):
            return f"About {user_context['current_topic']}: {data[user_context['current_topic']]}"
    
    return None

def get_ai_response(message):
    """Get response from Ollama AI model with optimized settings for speed"""
    try:
        logger.info(f"Sending request to Ollama for message: {message[:50]}...")
        
        # System prompt to enforce brevity and specific persona
        system_instruction = "You are a helpful assistant. Answer clearly and shortly."

        # Make request to Ollama API
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3",
                "prompt": message,
                "system": system_instruction,  # Inject system prompt for context
                "stream": False,
                "options": {
                    "temperature": 0.7,       # Balanced creativity
                    "top_p": 0.9,
                    "num_predict": 100        # Fix: Limit words to speed up response
                }
            },
            timeout=90  # Fix: Increase timeout to 90s for slower PCs
        )
        
        # Check if request was successful
        response.raise_for_status()
        
        # Parse response
        response_data = response.json()
        
        if "response" in response_data:
            ai_response = response_data["response"].strip()
            logger.info(f"Successfully got AI response: {ai_response[:50]}...")
            return ai_response
        else:
            logger.error(f"Unexpected response format from Ollama: {response_data}")
            return "I received an empty response from the AI. Please try again."
            
    except requests.exceptions.ConnectionError:
        logger.error("Cannot connect to Ollama. Make sure Ollama is running on localhost:11434")
        return "My AI brain is currently offline. Please ensure Ollama is running."
    except requests.exceptions.Timeout:
        logger.warning("Request to Ollama timed out")
        return "I'm taking too long to think. Please ask a simpler question."
    except Exception as e:
        logger.error(f"Error in get_ai_response: {e}")
        return "I encountered an error processing your request."

@app.route("/chat", methods=["POST"])
def chat():
    """Main chat endpoint that handles user messages and returns responses"""
    try:
        # Debug: Log incoming request to console
        print(f"\n[DEBUG] Incoming POST request to /chat at {datetime.now().time()}")
        
        # Get request data
        request_data = request.get_json()
        print(f"[DEBUG] Request Payload: {request_data}")

        if not request_data:
            logger.error("No JSON data received")
            return jsonify({
                "reply": "I'm having trouble understanding your message. Please try again.",
                "source": "error",
                "error": "No data received"
            }), 400

        user_msg = request_data.get("message", "").strip()
        user_id = request_data.get("user_id", "default")

        if not user_msg:
            logger.warning("Empty message received")
            return jsonify({
                "reply": "Please enter a message to chat with me.",
                "source": "error",
                "error": "Empty message"
            }), 400

        print(f"Processing message: {user_msg}")

        # Try to get contextual response first
        contextual_reply = get_contextual_response(user_msg, user_id)
        
        if contextual_reply:
            logger.info("Returning contextual response")
            return jsonify({
                "reply": contextual_reply,
                "source": "contextual",
                "success": True
            })

        # If no contextual match, try exact keyword matching
        for key in data:
            if key in user_msg.lower():
                logger.info(f"Found keyword match: {key}")
                return jsonify({
                    "reply": data[key],
                    "source": "keyword",
                    "success": True
                })

        # AI fallback
        logger.info("Using AI fallback response")
        ai_reply = get_ai_response(user_msg)
        
        return jsonify({
            "reply": ai_reply,
            "source": "ai",
            "success": True
        })

    except Exception as e:
        print(f"ERROR in /chat: {e}")
        logger.error(f"Error in chat endpoint: {e}")
        return jsonify({
            "reply": "I'm having trouble connecting right now. Please try again in a moment.",
            "source": "error",
            "error": str(e),
            "success": False
        }), 500

@app.route("/chat", methods=["GET"])
def chat_get():
    """GET endpoint for testing"""
    return jsonify({
        "status": "chat_endpoint_ready",
        "message": "Send POST request with {\"message\": \"your message\"} to get responses"
    })

@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "ok",
        "timestamp": datetime.now().isoformat(),
        "data_loaded": len(data) > 0
    })

@app.route("/reset_context", methods=["POST"])
def reset_context():
    """Reset conversation context for a user"""
    user_id = request.json.get("user_id", "default")
    if user_id in conversation_context:
        conversation_context[user_id] = {
            "last_keywords": [],
            "conversation_history": [],
            "current_topic": None
        }
    return jsonify({"status": "context_reset", "user_id": user_id})

@app.route("/", methods=["GET"])
def serve_chatbot():
    """Serve the chatbot HTML interface"""
    try:
        with open("index.html", "r") as f:
            html_content = f.read()
        return html_content
    except Exception as e:
        logger.error(f"Failed to serve HTML: {e}")
        return jsonify({"error": "Failed to load chatbot interface"}), 500

@app.route("/<path:filename>")
def serve_static(filename):
    """Serve static files like script.js and style.css"""
    return send_from_directory('.', filename)

if __name__ == "__main__":
    print("\n---------------------------------------------------------")
    print("🚀 Flask Chatbot Server Running")
    print("📡 URL: http://127.0.0.1:5000")
    print("---------------------------------------------------------\n")
    # Run Flask app on specific host and port with debug mode
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)
