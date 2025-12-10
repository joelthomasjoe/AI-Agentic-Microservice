const API_BASE = 'http://localhost:8000';
let conversationHistory = [];

// Check API status on load
async function checkStatus() {
    try {
        const response = await fetch(`${API_BASE}/health`);
        const data = await response.json();
        
        const statusEl = document.getElementById('status');
        const statusText = document.getElementById('status-text');
        
        if (data.ollama_connected) {
            statusEl.classList.remove('disconnected');
            statusText.textContent = 'Connected';
            document.getElementById('model-name').textContent = data.model || 'Llama 3.2';
        } else {
            statusEl.classList.add('disconnected');
            statusText.textContent = 'Disconnected';
        }
    } catch (error) {
        document.getElementById('status').classList.add('disconnected');
        document.getElementById('status-text').textContent = 'Error';
    }
}

// Send message to agent
async function sendMessage() {
    const input = document.getElementById('message-input');
    const message = input.value.trim();
    const streamToggle = document.getElementById('stream-toggle').checked;
    
    if (!message) return;
    
    // Disable input
    input.disabled = true;
    document.getElementById('send-btn').disabled = true;
    
    // Add user message to chat
    addMessage('user', message);
    input.value = '';
    
    // Show typing indicator
    const typingId = addTypingIndicator();
    
    try {
        if (streamToggle) {
            await streamAgentResponse(message);
        } else {
            await getAgentResponse(message);
        }
    } catch (error) {
        addMessage('error', `Error: ${error.message}`);
    } finally {
        removeTypingIndicator(typingId);
        input.disabled = false;
        document.getElementById('send-btn').disabled = false;
        input.focus();
    }
}

// Get non-streaming response
async function getAgentResponse(message) {
    const response = await fetch(`${API_BASE}/agent`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            message: message,
            stream: false,
            max_iterations: 10
        })
    });
    
    if (!response.ok) {
        let errorText = '';
        try {
            const errorData = await response.json();
            errorText = errorData.detail || errorData.message || `HTTP ${response.status}`;
        } catch (e) {
            errorText = await response.text() || `HTTP ${response.status}`;
        }
        throw new Error(`Server error: ${errorText}`);
    }
    
    const data = await response.json();
    
    // Build response message
    let responseText = '';
    if (data.conversation_history && data.conversation_history.length > 0) {
        data.conversation_history.forEach(step => {
            if (step.thought) {
                responseText += `💭 ${step.thought}\n\n`;
            }
            if (step.action && step.action !== 'Final Answer') {
                responseText += `🔧 Using tool: ${step.action}\n`;
                responseText += `📥 Input: ${JSON.stringify(step.action_input, null, 2)}\n\n`;
                responseText += `📤 Result: ${JSON.stringify(step.tool_result, null, 2)}\n\n`;
            }
        });
    }
    
    responseText += `\n✅ **Final Answer:**\n${data.response}`;
    
    addMessage('assistant', responseText, data);
}

// Stream agent response
async function streamAgentResponse(message) {
    const response = await fetch(`${API_BASE}/agent`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            message: message,
            stream: true,
            max_iterations: 10
        })
    });
    
    if (!response.ok) {
        let errorText = '';
        try {
            const errorData = await response.json();
            errorText = errorData.detail || errorData.message || `HTTP ${response.status}`;
        } catch (e) {
            errorText = await response.text() || `HTTP ${response.status}`;
        }
        throw new Error(`Server error: ${errorText}`);
    }
    
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';
    let messageId = addMessage('assistant', '');
    let currentData = { thoughts: [], toolCalls: [], finalAnswer: '' };
    
    while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        
        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop();
        
        for (const line of lines) {
            if (line.startsWith('data: ')) {
                const data = line.slice(6);
                if (data === '[DONE]') continue;
                
                try {
                    const parsed = JSON.parse(data);
                    updateStreamingMessage(messageId, parsed, currentData);
                } catch (e) {
                    // Ignore parse errors
                }
            }
        }
    }
    
    // Final update
    finalizeStreamingMessage(messageId, currentData);
}

// Update streaming message
function updateStreamingMessage(messageId, data, currentData) {
    const messageEl = document.getElementById(messageId);
    if (!messageEl) return;
    
    let content = '';
    
    if (data.type === 'thought' && data.content) {
        currentData.thoughts.push(data.content);
        content += `💭 **Thought:** ${data.content}\n\n`;
    }
    
    if (data.type === 'tool_call') {
        currentData.toolCalls.push(data);
        content += `🔧 **Using tool:** ${data.tool}\n`;
        content += `📥 **Input:** ${JSON.stringify(data.input, null, 2)}\n\n`;
    }
    
    if (data.type === 'tool_result') {
        content += `📤 **Result:** ${JSON.stringify(data.result, null, 2)}\n\n`;
    }
    
    if (data.type === 'final_answer') {
        currentData.finalAnswer = data.content;
        content += `\n✅ **Final Answer:**\n${data.content}`;
    }
    
    if (data.type === 'thinking' && data.chunk) {
        // Just show thinking indicator
        return;
    }
    
    messageEl.innerHTML = formatMessage(content);
}

// Finalize streaming message
function finalizeStreamingMessage(messageId, currentData) {
    const messageEl = document.getElementById(messageId);
    if (!messageEl) return;
    
    let content = '';
    
    if (currentData.thoughts.length > 0) {
        content += currentData.thoughts.map(t => `💭 ${t}`).join('\n\n') + '\n\n';
    }
    
    if (currentData.toolCalls.length > 0) {
        currentData.toolCalls.forEach(call => {
            content += `🔧 **Tool:** ${call.tool}\n`;
            content += `📥 **Input:** ${JSON.stringify(call.input, null, 2)}\n\n`;
        });
    }
    
    if (currentData.finalAnswer) {
        content += `\n✅ **Final Answer:**\n${currentData.finalAnswer}`;
    }
    
    messageEl.innerHTML = formatMessage(content);
}

// Format message with markdown-like syntax
function formatMessage(text) {
    let html = text;
    
    // Bold
    html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    
    // Code blocks
    html = html.replace(/```([\s\S]*?)```/g, '<pre><code>$1</code></pre>');
    
    // Inline code
    html = html.replace(/`([^`]+)`/g, '<code>$1</code>');
    
    // Line breaks
    html = html.replace(/\n/g, '<br>');
    
    // Tool call sections
    html = html.replace(/(🔧.*?)(?=💭|🔧|✅|$)/gs, '<div class="tool-call">$1</div>');
    
    // Tool results
    html = html.replace(/(📤.*?)(?=💭|🔧|✅|$)/gs, '<div class="tool-result">$1</div>');
    
    return html;
}

// Add message to chat
function addMessage(role, text, data = null) {
    const messagesEl = document.getElementById('chat-messages');
    const messageId = 'msg-' + Date.now();
    const messageEl = document.createElement('div');
    messageEl.id = messageId;
    messageEl.className = `message ${role}`;
    
    if (role === 'assistant' && data) {
        messageEl.innerHTML = formatMessage(text);
    } else {
        messageEl.textContent = text;
    }
    
    messagesEl.appendChild(messageEl);
    messagesEl.scrollTop = messagesEl.scrollHeight;
    
    return messageId;
}

// Add typing indicator
function addTypingIndicator() {
    const messagesEl = document.getElementById('chat-messages');
    const indicatorId = 'typing-' + Date.now();
    const indicator = document.createElement('div');
    indicator.id = indicatorId;
    indicator.className = 'message assistant typing-indicator';
    indicator.innerHTML = '<span></span><span></span><span></span>';
    messagesEl.appendChild(indicator);
    messagesEl.scrollTop = messagesEl.scrollHeight;
    return indicatorId;
}

// Remove typing indicator
function removeTypingIndicator(id) {
    const indicator = document.getElementById(id);
    if (indicator) {
        indicator.remove();
    }
}

// Clear chat
function clearChat() {
    const messagesEl = document.getElementById('chat-messages');
    messagesEl.innerHTML = `
        <div class="message system">
            <p>Chat cleared. How can I help you?</p>
        </div>
    `;
    conversationHistory = [];
}

// Set example query
function setExample(text) {
    document.getElementById('message-input').value = text;
    document.getElementById('message-input').focus();
}

// Enter key to send
document.getElementById('message-input').addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

// Check status on load
checkStatus();
setInterval(checkStatus, 30000); // Check every 30 seconds

