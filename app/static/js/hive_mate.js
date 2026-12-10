/**
 * HIVEMATE AI CONVERSATIONAL CHATBOT CLIENT
 * Powered by Google Gemini with DB Grounding, Universal Knowledge & Web Speech API
 */

let hhChatHistory = [];

document.addEventListener('DOMContentLoaded', function () {
    const chatInput = document.getElementById('hiveMateInput');
    const sendBtn = document.getElementById('hiveMateSendBtn');
    const micBtn = document.getElementById('hiveMateMicBtn');
    const messagesBox = document.getElementById('hiveMateMessages');
    const clearBtn = document.getElementById('clearChatBtn');
    const promptChips = document.querySelectorAll('.hh-prompt-chip');

    if (!chatInput || !sendBtn || !messagesBox) return;

    // --- 1. Markdown Parser for Clean Bubble Rendering ---
    function parseMarkdown(raw) {
        if (!raw) return '';
        let escaped = raw
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;');

        // Stash fenced code blocks so markdown rules do not touch code content
        const codeBlocks = [];
        escaped = escaped.replace(/```([a-zA-Z0-9_\-\+]*)\n([\s\S]*?)```/g, function (match, lang, code) {
            const idx = codeBlocks.length;
            codeBlocks.push(`<pre><div class="d-flex justify-content-between align-items-center mb-1 text-muted small" style="font-size: 0.72rem;"><span>${lang || 'code'}</span><button type="button" class="btn btn-sm btn-dark py-0 px-2" style="font-size: 0.7rem;" onclick="hhCopyCode(this)">Copy</button></div><code>${code.trim()}</code></pre>`);
            return `@@CODEBLOCK_${idx}@@`;
        });

        // Inline code: `code`
        escaped = escaped.replace(/`([^`]+)`/g, '<code>$1</code>');

        // Headers
        escaped = escaped.replace(/^### (.*$)/gim, '<h6 class="fw-bold mt-2 mb-1">$1</h6>');
        escaped = escaped.replace(/^## (.*$)/gim, '<h5 class="fw-bold mt-2 mb-1">$1</h5>');
        escaped = escaped.replace(/^# (.*$)/gim, '<h5 class="fw-bold mt-2 mb-1">$1</h5>');

        // Lists BEFORE italic replacement so "* **Item**" isn't treated as italics
        escaped = escaped.replace(/^\s*[-*]\s+(.*)$/gim, '<li>$1</li>');
        escaped = escaped.replace(/^\s*\d+\.\s+(.*)$/gim, '<li>$1</li>');
        escaped = escaped.replace(/((?:<li>.*<\/li>\n?)+)/g, '<ul class="mb-2 mt-1 ps-3">$1</ul>');

        // Bold & Italics (strictly non-leading-space for single *)
        escaped = escaped.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
        escaped = escaped.replace(/(^|[^\*])\*([^\s*][^*]*?)\*/g, '$1<em>$2</em>');

        // Line breaks (convert remaining \n to <br>)
        escaped = escaped.replace(/\n{2,}/g, '<br><br>');
        escaped = escaped.replace(/\n/g, '<br>');

        // Restore code blocks
        escaped = escaped.replace(/@@CODEBLOCK_(\d+)@@/g, (_, idx) => codeBlocks[Number(idx)] || '');

        return escaped;
    }

    // --- 2. Append Chat Bubbles ---
    function appendMessage(text, isAi = false, isFallback = false) {
        const msgDiv = document.createElement('div');
        msgDiv.className = `hh-chat-bubble ${isAi ? 'hh-chat-bubble-ai' : 'hh-chat-bubble-user'}`;

        if (isAi) {
            const formatted = parseMarkdown(text);
            let badgeHtml = '';
            if (isFallback) {
                badgeHtml = '<div class="mt-2 text-muted small" style="font-size: 0.75rem;"><i class="bi bi-shield-check me-1 text-success"></i>Verified Offline Response</div>';
            }

            msgDiv.innerHTML = `
                <div>${formatted}</div>
                ${badgeHtml}
                <div class="hh-msg-actions">
                    <button type="button" class="hh-msg-btn" onclick="hhCopyMessage(this)"><i class="bi bi-clipboard"></i> Copy</button>
                    <button type="button" class="hh-msg-btn" onclick="hhSpeakMessage(this)"><i class="bi bi-volume-up"></i> Read Aloud</button>
                </div>
            `;
            // Add to history
            hhChatHistory.push({ role: 'assistant', text: text });
        } else {
            msgDiv.textContent = text;
            hhChatHistory.push({ role: 'user', text: text });
        }

        messagesBox.appendChild(msgDiv);
        messagesBox.scrollTop = messagesBox.scrollHeight;
    }

    // --- 3. Typing Indicator ---
    function appendTyping() {
        const typingDiv = document.createElement('div');
        typingDiv.id = 'hiveMateTyping';
        typingDiv.className = 'hh-chat-bubble hh-chat-bubble-ai d-inline-flex align-items-center gap-2 text-muted';
        typingDiv.innerHTML = `
            <div class="hh-typing-dots">
                <span></span><span></span><span></span>
            </div>
            <span class="small">HiveMate AI is thinking...</span>
        `;
        messagesBox.appendChild(typingDiv);
        messagesBox.scrollTop = messagesBox.scrollHeight;
    }

    function removeTyping() {
        const typing = document.getElementById('hiveMateTyping');
        if (typing) typing.remove();
    }

    // --- 4. Send Query to Backend ---
    async function handleSend(textToSend) {
        const query = (textToSend || chatInput.value).trim();
        if (!query) return;

        appendMessage(query, false);
        chatInput.value = '';
        chatInput.style.height = 'auto';
        chatInput.focus();
        appendTyping();

        try {
            const csrfMeta = document.querySelector('meta[name="csrf-token"]');
            const csrfToken = csrfMeta ? csrfMeta.getAttribute('content') : '';
            const headers = { 'Content-Type': 'application/json' };
            if (csrfToken) {
                headers['X-CSRFToken'] = csrfToken;
            }
            const resp = await fetch('/hivemate/ask', {
                method: 'POST',
                headers: headers,
                body: JSON.stringify({
                    query: query,
                    history: hhChatHistory.slice(-8)
                })
            });

            removeTyping();

            if (resp.ok) {
                const data = await resp.json();
                appendMessage(data.answer, true, data.is_fallback);
            } else {
                appendMessage("I apologize, but I encountered an error while processing your request. Please try asking again shortly.", true);
            }
        } catch (err) {
            removeTyping();
            appendMessage("Network connection interrupted. Please verify your connection and try again.", true);
        }
    }

    // --- 5. Event Listeners ---
    sendBtn.addEventListener('click', () => handleSend());

    chatInput.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSend();
        }
    });

    // Auto-expand textarea as user types
    chatInput.addEventListener('input', function () {
        this.style.height = 'auto';
        this.style.height = Math.min(this.scrollHeight, 120) + 'px';
    });

    // Quick Prompt Chips
    promptChips.forEach(chip => {
        chip.addEventListener('click', function () {
            const query = this.dataset.query || this.textContent.trim();
            handleSend(query);
        });
    });

    // Clear Chat
    if (clearBtn) {
        clearBtn.addEventListener('click', function () {
            if (confirm("Clear current conversation history?")) {
                hhChatHistory = [];
                messagesBox.innerHTML = `
                    <div class="hh-chat-bubble hh-chat-bubble-ai">
                        <div class="d-flex align-items-center gap-2 mb-2">
                            <div class="rounded-circle p-1 d-flex align-items-center justify-content-center" style="width: 28px; height: 28px; background: linear-gradient(135deg, #2563EB, #7C3AED); color: #fff;">
                                <i class="bi bi-cpu" style="font-size: 0.85rem;"></i>
                            </div>
                            <strong>Conversation Cleared</strong>
                        </div>
                        <div>I'm ready! Ask me anything about your hostel records, academics, coding, or college life.</div>
                    </div>
                `;
            }
        });
    }

    // --- 6. Voice Dictation (Speech Recognition) ---
    if (micBtn) {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (SpeechRecognition) {
            const recognition = new SpeechRecognition();
            recognition.continuous = false;
            recognition.interimResults = false;
            recognition.lang = 'en-US';

            let isRecording = false;

            micBtn.addEventListener('click', function () {
                if (isRecording) {
                    recognition.stop();
                } else {
                    try {
                        recognition.start();
                    } catch (e) {
                        console.error('Speech recognition start error:', e);
                    }
                }
            });

            recognition.onstart = function () {
                isRecording = true;
                micBtn.classList.add('recording');
                micBtn.setAttribute('title', 'Listening... Click to stop');
                chatInput.placeholder = 'Listening... Speak your question now';
            };

            recognition.onresult = function (event) {
                const transcript = event.results[0][0].transcript;
                if (transcript) {
                    chatInput.value = transcript;
                    chatInput.style.height = 'auto';
                    chatInput.style.height = Math.min(chatInput.scrollHeight, 120) + 'px';
                }
            };

            recognition.onerror = function (event) {
                console.warn('Speech recognition error:', event.error);
                recognition.stop();
            };

            recognition.onend = function () {
                isRecording = false;
                micBtn.classList.remove('recording');
                micBtn.setAttribute('title', 'Speak your question (Voice Dictation)');
                chatInput.placeholder = 'Ask HiveMate anything about hostel dining, complaints, coding, or college life...';
            };
        } else {
            micBtn.style.display = 'none'; // Hide if browser doesn't support Web Speech
        }
    }
});

// --- 7. Global Message Action Helpers ---
function hhCopyMessage(btn) {
    const bubble = btn.closest('.hh-chat-bubble');
    if (!bubble) return;
    const clone = bubble.cloneNode(true);
    const actions = clone.querySelector('.hh-msg-actions');
    if (actions) actions.remove();
    const text = clone.innerText.trim();

    navigator.clipboard.writeText(text).then(() => {
        const originalHtml = btn.innerHTML;
        btn.innerHTML = '<i class="bi bi-check2 text-success"></i> Copied!';
        setTimeout(() => { btn.innerHTML = originalHtml; }, 2000);
    });
}

function hhCopyCode(btn) {
    const pre = btn.closest('pre');
    if (!pre) return;
    const code = pre.querySelector('code');
    if (!code) return;

    navigator.clipboard.writeText(code.innerText.trim()).then(() => {
        const originalText = btn.textContent;
        btn.textContent = 'Copied!';
        setTimeout(() => { btn.textContent = originalText; }, 1800);
    });
}

function hhSpeakMessage(btn) {
    if (!('speechSynthesis' in window)) {
        alert("Text-to-speech is not supported by your browser.");
        return;
    }

    if (window.speechSynthesis.speaking) {
        window.speechSynthesis.cancel();
        btn.innerHTML = '<i class="bi bi-volume-up"></i> Read Aloud';
        return;
    }

    const bubble = btn.closest('.hh-chat-bubble');
    if (!bubble) return;
    const clone = bubble.cloneNode(true);
    const actions = clone.querySelector('.hh-msg-actions');
    if (actions) actions.remove();
    const text = clone.innerText.trim();

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 1.0;
    utterance.pitch = 1.0;

    btn.innerHTML = '<i class="bi bi-stop-circle text-danger"></i> Stop';

    utterance.onend = function () {
        btn.innerHTML = '<i class="bi bi-volume-up"></i> Read Aloud';
    };
    utterance.onerror = function () {
        btn.innerHTML = '<i class="bi bi-volume-up"></i> Read Aloud';
    };

    window.speechSynthesis.speak(utterance);
}
