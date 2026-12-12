/**
 * TiffinBot - Interactive Floating Assistant Widget
 */

const Chatbot = {
  sessionId: '',
  isOpen: false,
  isTyping: false,

  init() {
    // Generate or fetch session ID
    let sid = sessionStorage.getItem('tiffin_chat_session');
    if (!sid) {
      sid = 'tiffin_' + Math.random().toString(36).substring(2, 10);
      sessionStorage.setItem('tiffin_chat_session', sid);
    }
    this.sessionId = sid;

    // Bind DOM events
    const triggerBtn = document.getElementById('chatbot-trigger-btn');
    const closeBtn = document.getElementById('chatbot-close-btn');
    const chatInput = document.getElementById('chatbot-input');
    const sendBtn = document.getElementById('chatbot-send-btn');

    if (triggerBtn) triggerBtn.addEventListener('click', () => this.toggle());
    if (closeBtn) closeBtn.addEventListener('click', () => this.toggle(false));
    if (sendBtn) sendBtn.addEventListener('click', () => this.handleSend());

    if (chatInput) {
      chatInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
          e.preventDefault();
          this.handleSend();
        }
      });
    }

    // Load initial suggestions
    this.fetchSuggestions();
  },

  toggle(force = null) {
    const windowEl = document.getElementById('chatbot-window');
    const triggerBadge = document.getElementById('chatbot-unread-dot');
    if (!windowEl) return;

    this.isOpen = force !== null ? force : !this.isOpen;
    if (this.isOpen) {
      windowEl.classList.remove('hidden', 'scale-95', 'opacity-0');
      windowEl.classList.add('scale-100', 'opacity-100');
      if (triggerBadge) triggerBadge.classList.add('hidden');
      
      const input = document.getElementById('chatbot-input');
      if (input) setTimeout(() => input.focus(), 150);
      this.scrollToBottom();
    } else {
      windowEl.classList.add('scale-95', 'opacity-0');
      setTimeout(() => windowEl.classList.add('hidden'), 200);
    }
  },

  async fetchSuggestions() {
    try {
      const res = await fetch('/api/chat/suggestions');
      const data = await res.json();
      if (data.success && data.suggestions) {
        this.renderChips(data.suggestions);
      }
    } catch (e) {
      console.warn('Could not load suggestions', e);
    }
  },

  async handleSend(textOverride = null) {
    if (this.isTyping) return;

    const input = document.getElementById('chatbot-input');
    const text = (textOverride || (input ? input.value : '')).trim();
    if (!text) return;

    if (input && !textOverride) input.value = '';

    // Append user message
    this.appendMessage('user', text);
    this.setTyping(true);

    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: text,
          session_id: this.sessionId
        })
      });

      const data = await res.json();
      this.setTyping(false);

      if (data.success) {
        this.appendMessage('bot', data.reply, data.action_buttons);
        if (data.quick_chips && data.quick_chips.length > 0) {
          this.renderChips(data.quick_chips);
        }
      } else {
        this.appendMessage('bot', 'Sorry, I had trouble processing that. Please try again!');
      }
    } catch (err) {
      this.setTyping(false);
      this.appendMessage('bot', '⚠️ Connection error. Please check your network and try again.');
    }
  },

  appendMessage(sender, text, actionButtons = []) {
    const list = document.getElementById('chatbot-messages');
    if (!list) return;

    const msgWrapper = document.createElement('div');
    msgWrapper.className = `flex gap-2.5 my-3 ${sender === 'user' ? 'justify-end' : 'justify-start'}`;

    const formattedText = this.formatMarkdown(text);

    let buttonsHtml = '';
    if (actionButtons && actionButtons.length > 0) {
      buttonsHtml = `<div class="flex flex-wrap gap-1.5 mt-2.5 pt-2 border-t border-orange-200">`;
      actionButtons.forEach(btn => {
        buttonsHtml += `
          <a href="${btn.url}" class="inline-flex items-center gap-1 px-3 py-1 bg-orange-600 hover:bg-orange-700 text-white text-xs font-semibold rounded-lg shadow-sm transition">
            ${btn.label} →
          </a>
        `;
      });
      buttonsHtml += `</div>`;
    }

    if (sender === 'user') {
      msgWrapper.innerHTML = `
        <div class="max-w-[85%] px-4 py-2.5 rounded-2xl chat-bubble-user text-sm shadow-sm leading-relaxed">
          ${formattedText}
        </div>
      `;
    } else {
      msgWrapper.innerHTML = `
        <div class="w-8 h-8 rounded-full bg-gradient-to-tr from-orange-500 to-amber-500 text-white flex items-center justify-center font-bold text-xs shrink-0 shadow-sm">
          🍲
        </div>
        <div class="max-w-[85%] px-4 py-2.5 rounded-2xl chat-bubble-bot text-sm text-gray-800 shadow-sm leading-relaxed border border-gray-100">
          ${formattedText}
          ${buttonsHtml}
        </div>
      `;
    }

    list.appendChild(msgWrapper);
    this.scrollToBottom();
  },

  renderChips(chips) {
    const container = document.getElementById('chatbot-chips-container');
    if (!container) return;

    let html = '';
    chips.forEach(chip => {
      html += `
        <button type="button" class="chat-chip shrink-0 px-3 py-1.5 bg-orange-50 hover:bg-orange-100 text-orange-900 border border-orange-200 rounded-full text-xs font-medium transition cursor-pointer" data-query="${chip.query}">
          ${chip.label}
        </button>
      `;
    });
    container.innerHTML = html;

    container.querySelectorAll('.chat-chip').forEach(btn => {
      btn.addEventListener('click', () => {
        const query = btn.getAttribute('data-query');
        this.handleSend(query);
      });
    });

    this.scrollToBottom();
  },

  setTyping(typing) {
    this.isTyping = typing;
    const typingEl = document.getElementById('chatbot-typing-indicator');
    if (typingEl) {
      typingEl.classList.toggle('hidden', !typing);
    }
    if (typing) this.scrollToBottom();
  },

  formatMarkdown(content) {
    if (!content) return '';
    let text = content
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');

    // Bold
    text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    // Italic
    text = text.replace(/\*(.*?)\*/g, '<em>$1</em>');
    text = text.replace(/_(.*?)_/g, '<em>$1</em>');
    // Code
    text = text.replace(/`([^`]+)`/g, '<code class="bg-gray-200 px-1 py-0.5 rounded text-xs text-orange-700 font-mono">$1</code>');
    // Links
    text = text.replace(/\[(.*?)\]\((.*?)\)/g, '<a href="$2" class="text-orange-600 underline font-semibold hover:text-orange-800">$1</a>');
    // Newlines
    text = text.replace(/\n/g, '<br>');

    return text;
  },

  scrollToBottom() {
    const list = document.getElementById('chatbot-messages');
    if (list) {
      setTimeout(() => {
        list.scrollTop = list.scrollHeight;
      }, 50);
    }
  }
};

document.addEventListener('DOMContentLoaded', () => {
  Chatbot.init();
});
