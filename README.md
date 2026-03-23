# Website Chatbot

A modern, responsive chatbot built with Python Flask backend and HTML/CSS/JavaScript frontend. Features hybrid response logic with keyword matching and AI fallback using Ollama.

## Features

### Backend (Flask)
- ✅ Robust error handling and logging
- ✅ Hybrid response system (data.json first, then AI fallback)
- ✅ Conversation context management
- ✅ Health check endpoints
- ✅ Proper JSON response format
- ✅ Ollama AI integration with fallback handling

### Frontend
- ✅ Modern chatbot UI with message bubbles
- ✅ User messages (right) and bot messages (left)
- ✅ Typing indicators
- ✅ Scrollable chat area
- ✅ Responsive design for mobile devices
- ✅ Robust error handling for API connections
- ✅ Connection status monitoring

### Key Improvements
- ✅ Fixed Flask backend with proper POST handling
- ✅ Separated frontend files (HTML, CSS, JS)
- ✅ Enhanced error handling throughout
- ✅ Proper JSON response format validation
- ✅ Connection health monitoring
- ✅ User context management for better conversations

## Files Structure

```
website-chatbot/
├── app.py              # Flask backend server
├── index.html          # Main HTML structure
├── style.css           # Modern CSS styling
├── script.js           # JavaScript functionality
├── data.json           # Keyword responses database
├── test_implementation.py  # Test script
└── README.md           # This file
```

## Installation & Setup

### 1. Install Dependencies
```bash
pip install flask flask-cors requests
```

### 2. Start the Flask Server
```bash
python app.py
```
The server will run on `http://127.0.0.1:5000`

### 3. Open the Chatbot
Open `index.html` in your web browser to access the chatbot interface.

### 4. Optional: Setup Ollama for AI Responses
Install [Ollama](https://ollama.ai) and run:
```bash
ollama pull llama3
```

## API Endpoints

### POST /chat
Main chat endpoint that processes user messages.

**Request:**
```json
{
  "message": "Your message here",
  "user_id": "unique_user_id"
}
```

**Response:**
```json
{
  "reply": "Bot response",
  "source": "contextual|keyword|ai|error",
  "success": true
}
```

### GET /health
Health check endpoint to verify server status.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-03-23T17:58:43.198406",
  "data_loaded": true
}
```

### POST /reset_context
Reset conversation context for a user.

**Request:**
```json
{
  "user_id": "user_id_to_reset"
}
```

## Response Sources

1. **contextual**: Smart matching based on conversation context and keyword patterns
2. **keyword**: Direct keyword matching from data.json
3. **ai**: AI-generated response from Ollama (when available)
4. **error**: Error response when backend or AI is unavailable

## Usage Examples

### Basic Messages
- "What services do you offer?" → Returns service information from data.json
- "How much does it cost?" → Returns pricing information
- "Where are you located?" → Returns location information
- "Hello" → Returns greeting response

### AI Fallback
When no keyword matches are found, the system falls back to AI responses (if Ollama is running).

### Error Handling
- If backend is unreachable: Shows friendly error message
- If Ollama is not running: Shows appropriate error and continues with keyword matching
- If message is empty: Prompts user to enter a message

## Testing

Run the test script to verify all functionality:

```bash
python test_implementation.py
```

This will test:
- Health check endpoint
- Chat functionality with various message types
- Reset context functionality
- Error handling

## Frontend Features

### Modern UI
- Clean, professional chat interface
- Message bubbles with different styling for user and bot
- Typing indicators when processing
- Status indicator showing connection status

### Error Handling
- Connection error messages
- Backend unavailability warnings
- Graceful degradation when AI is not available

### Responsive Design
- Works on desktop and mobile devices
- Flexible layout that adapts to screen size
- Touch-friendly interface

## Backend Features

### Smart Response Logic
1. **Contextual Matching**: Uses enhanced keyword patterns and conversation history
2. **Keyword Matching**: Direct lookup in data.json
3. **AI Fallback**: Uses Ollama for complex queries
4. **Error Handling**: Graceful degradation when services are unavailable

### Logging
Comprehensive logging for debugging:
- Request processing
- AI API calls
- Error conditions
- Response sources

### Conversation Context
- Tracks user conversation history
- Maintains context across multiple messages
- Smart topic detection and follow-up

## Troubleshooting

### Common Issues

1. **"Backend not available" error**
   - Ensure Flask server is running: `python app.py`
   - Check that port 5000 is not in use

2. **"Ollama not running" error**
   - Install Ollama: https://ollama.ai
   - Start Ollama service
   - Pull llama3 model: `ollama pull llama3`

3. **CORS issues**
   - Flask-CORS is configured to allow all origins
   - Should work with local file:// protocol

4. **JSON parsing errors**
   - Ensure data.json is valid JSON
   - Check Flask server logs for details

### Debug Mode
Start Flask with debug mode for detailed error messages:
```bash
export FLASK_ENV=development
python app.py
```

## Customization

### Adding New Responses
Edit `data.json` to add new keyword responses:
```json
{
  "new_keyword": "Response for new keyword"
}
```

### Modifying AI Settings
Edit the `get_ai_response()` function in `app.py` to change:
- Model name
- Temperature settings
- Timeout duration
- API endpoint

### Styling Changes
Modify `style.css` to customize:
- Colors and themes
- Message bubble styles
- Layout and spacing
- Responsive breakpoints

## Security Notes

- CORS is enabled for development
- For production, configure specific origins
- Input validation is implemented
- Error messages don't expose sensitive information

## License

This project is open source and available under the MIT License.

## Support

For issues and questions:
1. Check the troubleshooting section above
2. Run the test script to verify functionality
3. Check Flask server logs for backend issues
4. Verify frontend console for JavaScript errors