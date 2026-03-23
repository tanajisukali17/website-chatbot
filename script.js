// Chatbot JavaScript functionality
const chatMessages = document.getElementById('chat-messages');
const userInput = document.getElementById('user-input');
const sendButton = document.getElementById('send-btn');
const errorMessage = document.getElementById('error-message');

// Generate unique user ID for conversation context
const userId = 'user_' + Math.random().toString(36).substr(2, 9);

// API endpoints - using relative URLs for proper connection
// FIXED: Dynamic URL detection
// Agar hum Flask (port 5000) par hain, toh relative URL use karo
// Agar hum file:// ya Live Server (port 5500) par hain, toh full URL use karo
const getBaseUrl = () => {
    const port = window.location.port;
    if (port === '5000') {
        return ''; // Relative path for Flask
    }
    return 'http://127.0.0.1:5000'; // Absolute path for others
};

const BASE_URL = getBaseUrl();

const API_ENDPOINTS = {
    chat: `${BASE_URL}/chat`,
    health: `${BASE_URL}/health`,
    reset: `${BASE_URL}/reset_context`
};

// Connection state
let isBackendConnected = false;
let connectionCheckInterval;

/**
 * Add a message to the chat interface
 * @param {string} message - The message content
 * @param {boolean} isUser - Whether the message is from user
 * @param {string|null} source - Source of the message (contextual, keyword, ai, error)
 */
function addMessage(message, isUser, source = null) {
    // Hide error message when new messages are added
    errorMessage.style.display = 'none';
    
    const messageDiv = document.createElement('div');
    messageDiv.className = isUser ? 'message user-message' : 'message bot-message';
    messageDiv.textContent = message;
    
    // Add source indicator for bot messages
    if (!isUser && source) {
        const sourceSpan = document.createElement('span');
        sourceSpan.style.fontSize = '0.7rem';
        sourceSpan.style.opacity = '0.7';
        sourceSpan.style.marginTop = '4px';
        sourceSpan.style.display = 'block';
        
        let sourceText = '';
        switch(source) {
            case 'contextual':
                sourceText = '(Smart Response)';
                break;
            case 'keyword':
                sourceText = '(Quick Answer)';
                break;
            case 'ai':
                sourceText = '(AI Generated)';
                break;
            case 'error':
                sourceText = '(Connection Error)';
                break;
            default:
                sourceText = `(${source})`;
        }
        
        sourceSpan.textContent = sourceText;
        messageDiv.appendChild(sourceSpan);
    }
    
    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

/**
 * Show typing indicator
 */
function showTypingIndicator() {
    const typingDiv = document.createElement('div');
    typingDiv.className = 'typing-indicator';
    typingDiv.id = 'typing-indicator';
    typingDiv.innerHTML = `
        <div class="typing-dots">
            <div class="typing-dot"></div>
            <div class="typing-dot"></div>
            <div class="typing-dot"></div>
        </div>
        <span>Typing...</span>
    `;
    chatMessages.appendChild(typingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

/**
 * Hide typing indicator
 */
function hideTypingIndicator() {
    const typingIndicator = document.getElementById('typing-indicator');
    if (typingIndicator) {
        typingIndicator.remove();
    }
}

/**
 * Show error message
 * @param {string} message - Error message to display
 */
function showError(message) {
    errorMessage.textContent = message;
    errorMessage.style.display = 'block';
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

/**
 * Check backend connection status
 */
async function checkBackendConnection() {
    try {
        console.log(`Checking backend connection at: ${API_ENDPOINTS.health}`);
        
        const response = await fetch(API_ENDPOINTS.health, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            },
            cache: 'no-cache'
        });
        
        console.log('Health check response status:', response.status);
        
        if (response.ok) {
            const data = await response.json();
            console.log('Health check response:', data);
            
            if (data.status === 'ok') {
                isBackendConnected = true;
                console.log('✓ Backend connection successful');
                return true;
            }
        } else {
            console.warn('Health check failed with status:', response.status);
        }
    } catch (error) {
        console.warn('Backend connection check failed:', error);
        console.log('Full error details:', error.message);
    }
    
    isBackendConnected = false;
    return false;
}

/**
 * Send message to backend API
 * @param {string} message - User message
 */
async function sendMessageToAPI(message) {
    try {
        console.log(`📡 Sending request to: ${API_ENDPOINTS.chat}`);
        
        const response = await fetch(API_ENDPOINTS.chat, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ 
                message: message,
                user_id: userId
            }),
        });

        // Check if response is ok
        if (!response.ok) {
            console.error(`Server returned error: ${response.status}`);
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        // Parse response
        const data = await response.json();
        console.log("✅ Response received:", data);
        
        // Validate response format
        if (!data.reply) {
            throw new Error('Invalid response format from server');
        }

        return data;
        
    } catch (error) {
        console.error('❌ API Connection Error:', error);
        
        if (error.name === 'TypeError' && error.message === 'Failed to fetch') {
             console.error('Check: Is Flask running on port 5000? Is CORS enabled?');
        }
        
        // Return error response
        return {
            reply: "I'm having trouble connecting to the server. Please check your internet connection and try again.",
            source: 'error',
            success: false
        };
    }
}

/**
 * Send message function
 */
async function sendMessage() {
    const message = userInput.value.trim();
    if (!message) return;

    // Handle special commands
    if (message.toLowerCase() === 'clear') {
        clearConversation();
        return;
    }

    // Disable input during processing
    userInput.disabled = true;
    sendButton.disabled = true;
    sendButton.textContent = 'Sending...';

    // Add user message
    addMessage(message, true);
    userInput.value = '';

    // Show typing indicator
    showTypingIndicator();

    try {
        // Send to API
        const data = await sendMessageToAPI(message);
        
        // Hide typing indicator
        hideTypingIndicator();
        
        // Add bot response
        addMessage(data.reply, false, data.source || 'unknown');
        
    } catch (error) {
        console.error('Send message error:', error);
        hideTypingIndicator();
        showError("Sorry, I'm having trouble connecting. Please try again.");
    } finally {
        // Re-enable input
        userInput.disabled = false;
        sendButton.disabled = false;
        sendButton.textContent = 'Send';
    }
}

/**
 * Clear conversation
 */
async function clearConversation() {
    // Clear messages except the initial greeting
    chatMessages.innerHTML = '<div class="message bot-message">Hello! How can I help you today?</div>';
    
    try {
        // Reset context on server
        await fetch(API_ENDPOINTS.reset, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ user_id: userId }),
        });
    } catch (error) {
        console.error('Failed to reset context:', error);
    }
}

/**
 * Handle key press events
 * @param {KeyboardEvent} event - Key press event
 */
function handleKeyPress(event) {
    if (event.key === 'Enter') {
        sendMessage();
    }
}

/**
 * Initialize chatbot
 */
async function initChatbot() {
    // Check connection on load
    const isConnected = await checkBackendConnection();
    
    if (!isConnected) {
        showError("Chatbot backend is not available. Please start the Flask server.");
    }
    
    // Start periodic connection checks
    connectionCheckInterval = setInterval(async () => {
        const connected = await checkBackendConnection();
        if (!connected && !errorMessage.style.display) {
            showError("Connection to chatbot lost. Please check if the server is running.");
        }
    }, 10000); // Check every 10 seconds
}

// Initialize on page load
window.addEventListener('load', initChatbot);

// Clean up interval on page unload
window.addEventListener('beforeunload', () => {
    if (connectionCheckInterval) {
        clearInterval(connectionCheckInterval);
    }
});