/**
 * Universal Language Translator - Main JS Controller
 */

document.addEventListener('DOMContentLoaded', () => {
    // UI Elements
    const sourceLangSelect = document.getElementById('sourceLangSelect');
    const targetLangSelect = document.getElementById('targetLangSelect');
    const sourceText = document.getElementById('sourceText');
    const targetText = document.getElementById('targetText');
    const targetTextPlaceholder = document.getElementById('targetTextPlaceholder');
    const translateBtn = document.getElementById('translateBtn');
    const swapLangBtn = document.getElementById('swapLangBtn');
    const clearSourceBtn = document.getElementById('clearSourceBtn');
    const copyBtn = document.getElementById('copyBtn');
    const sourceTtsBtn = document.getElementById('sourceTtsBtn');
    const targetTtsBtn = document.getElementById('targetTtsBtn');
    const micBtn = document.getElementById('micBtn');
    const autoTranslateToggle = document.getElementById('autoTranslateToggle');
    const charCount = document.getElementById('charCount');
    const wordCount = document.getElementById('wordCount');
    const statusMessage = document.getElementById('statusMessage');
    const detectedLangBadge = document.getElementById('detectedLangBadge');
    const detectedLangName = document.getElementById('detectedLangName');
    const loadingSpinner = document.getElementById('loadingSpinner');
    const themeToggle = document.getElementById('themeToggle');
    const historyToggle = document.getElementById('historyToggle');
    const historySection = document.getElementById('historySection');
    const historyList = document.getElementById('historyList');
    const historyCount = document.getElementById('historyCount');
    const clearHistoryBtn = document.getElementById('clearHistoryBtn');
    const popularChips = document.getElementById('popularChips');
    const ttsAudio = document.getElementById('ttsAudio');
    const toast = document.getElementById('toast');
    const toastMsg = document.getElementById('toastMsg');

    // State Variables
    let languages = {};
    let debounceTimer = null;
    let recognition = null;
    let isRecording = false;

    // Initialize Application
    init();

    async function init() {
        loadThemePreference();
        await fetchLanguages();
        setupEventListeners();
        setupSpeechRecognition();
        renderHistory();
    }

    // Fetch Supported Languages from Python API
    async function fetchLanguages() {
        try {
            const res = await fetch('/api/languages');
            const data = await res.json();
            if (data.success && data.languages) {
                languages = data.languages;
                populateLanguageDropdowns();
            }
        } catch (err) {
            console.error('Failed to fetch languages:', err);
            showToast('Using offline language cache', 'warning');
        }
    }

    // Populate Select Dropdowns
    function populateLanguageDropdowns() {
        sourceLangSelect.innerHTML = '<option value="auto" selected>🌐 Auto Detect Language</option>';
        targetLangSelect.innerHTML = '';

        const sortedCodes = Object.keys(languages).sort((a, b) => {
            if (a === 'auto') return -1;
            return languages[a].name.localeCompare(languages[b].name);
        });

        sortedCodes.forEach(code => {
            if (code === 'auto') return;
            const lang = languages[code];
            const optSource = document.createElement('option');
            optSource.value = code;
            optSource.textContent = `${lang.flag} ${lang.name}`;
            sourceLangSelect.appendChild(optSource);

            const optTarget = document.createElement('option');
            optTarget.value = code;
            optTarget.textContent = `${lang.flag} ${lang.name}`;
            if (code === 'es') optTarget.selected = true; // Default target: Spanish
            targetLangSelect.appendChild(optTarget);
        });
    }

    // Event Listeners Setup
    function setupEventListeners() {
        // Typing & Auto-translate
        sourceText.addEventListener('input', handleSourceTextInput);

        // Language Select Changes
        sourceLangSelect.addEventListener('change', () => {
            updateDetectedBadge(null);
            triggerTranslation();
        });

        targetLangSelect.addEventListener('change', triggerTranslation);

        // Buttons
        translateBtn.addEventListener('click', () => performTranslation(true));
        swapLangBtn.addEventListener('click', handleSwapLanguages);
        clearSourceBtn.addEventListener('click', handleClearText);
        copyBtn.addEventListener('click', handleCopyTranslation);

        // Text-to-Speech
        sourceTtsBtn.addEventListener('click', () => speakText(sourceText.value, sourceLangSelect.value));
        targetTtsBtn.addEventListener('click', () => speakText(targetText.value, targetLangSelect.value));

        // Microphone Voice Input
        micBtn.addEventListener('click', toggleVoiceInput);

        // Theme Toggle
        themeToggle.addEventListener('click', toggleTheme);

        // History Drawer Toggle
        historyToggle.addEventListener('click', () => {
            historySection.classList.toggle('hidden');
        });

        clearHistoryBtn.addEventListener('click', clearHistory);

        // Popular Chips
        popularChips.addEventListener('click', (e) => {
            const btn = e.target.closest('.chip-btn');
            if (btn) {
                const langCode = btn.getAttribute('data-lang');
                if (langCode && languages[langCode]) {
                    targetLangSelect.value = langCode;
                    triggerTranslation();
                    showToast(`Target set to ${languages[langCode].name}`);
                }
            }
        });
    }

    // Handle Input Changes & Debounce
    function handleSourceTextInput() {
        const text = sourceText.value;
        const count = text.length;
        const words = text.trim() ? text.trim().split(/\s+/).length : 0;

        charCount.textContent = `${count} / 5000 chars`;
        wordCount.textContent = `${words} word${words === 1 ? '' : 's'}`;

        if (!text.trim()) {
            targetText.value = '';
            targetTextPlaceholder.classList.remove('hidden');
            statusMessage.textContent = 'Ready';
            updateDetectedBadge(null);
            return;
        }

        if (autoTranslateToggle.checked) {
            triggerTranslation();
        }
    }

    function triggerTranslation() {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => {
            performTranslation(false);
        }, 350);
    }

    // Perform Translation Request
    async function performTranslation(force = false) {
        const text = sourceText.value.trim();
        if (!text) return;

        showLoading(true);
        statusMessage.textContent = 'Translating...';

        try {
            const payload = {
                text: text,
                source_lang: sourceLangSelect.value,
                target_lang: targetLangSelect.value
            };

            const response = await fetch('/api/translate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            const result = await response.json();

            if (result.success) {
                targetText.value = result.translated_text;
                targetTextPlaceholder.classList.add('hidden');
                statusMessage.textContent = 'Translation Complete';

                // Auto-detect language badge
                if (sourceLangSelect.value === 'auto' && result.detected_source_lang) {
                    updateDetectedBadge(result.detected_source_lang);
                } else {
                    updateDetectedBadge(null);
                }

                // Save to history
                saveToHistory(
                    result.original_text,
                    result.translated_text,
                    result.detected_source_lang || sourceLangSelect.value,
                    targetLangSelect.value
                );

            } else {
                statusMessage.textContent = 'Error during translation';
                showToast(result.error || 'Translation failed', 'error');
            }
        } catch (err) {
            console.error('Translation Request Error:', err);
            statusMessage.textContent = 'Network Error';
            showToast('Unable to connect to translation server', 'error');
        } finally {
            showLoading(false);
        }
    }

    // Update Language Auto-Detect Badge
    function updateDetectedBadge(detectedCode) {
        if (detectedCode && languages[detectedCode]) {
            detectedLangName.textContent = languages[detectedCode].name;
            detectedLangBadge.classList.remove('hidden');
        } else {
            detectedLangBadge.classList.add('hidden');
        }
    }

    // Swap Languages
    function handleSwapLanguages() {
        const currentSource = sourceLangSelect.value;
        const currentTarget = targetLangSelect.value;

        if (currentSource === 'auto') {
            const detectedText = detectedLangName.textContent;
            // Find code for detected name
            const detectedCode = Object.keys(languages).find(c => languages[c].name === detectedText) || 'en';
            sourceLangSelect.value = currentTarget;
            targetLangSelect.value = detectedCode;
        } else {
            sourceLangSelect.value = currentTarget;
            targetLangSelect.value = currentSource;
        }

        // Swap Text Values
        const currentSourceText = sourceText.value;
        const currentTargetText = targetText.value;

        if (currentTargetText.trim()) {
            sourceText.value = currentTargetText;
            targetText.value = currentSourceText;
            handleSourceTextInput();
            performTranslation(true);
        }
    }

    // Clear Text
    function handleClearText() {
        sourceText.value = '';
        targetText.value = '';
        targetTextPlaceholder.classList.remove('hidden');
        handleSourceTextInput();
        sourceText.focus();
    }

    // Copy Translation to Clipboard
    async function handleCopyTranslation() {
        const text = targetText.value;
        if (!text) {
            showToast('Nothing to copy yet!', 'warning');
            return;
        }

        try {
            await navigator.clipboard.writeText(text);
            showToast('Copied to clipboard! 📋');

            // Button animation feedback
            copyBtn.innerHTML = '<i class="fa-solid fa-check"></i> Copied!';
            setTimeout(() => {
                copyBtn.innerHTML = '<i class="fa-solid fa-copy"></i> Copy';
            }, 2000);
        } catch (err) {
            console.error('Clipboard copy failed:', err);
            showToast('Failed to copy', 'error');
        }
    }

    // Text to Speech Function (Browser Web Speech API + gTTS Backend Fallback)
    async function speakText(text, langCode) {
        if (!text || !text.trim()) {
            showToast('Enter text to hear speech!', 'warning');
            return;
        }

        const cleanLang = langCode === 'auto' ? 'en' : langCode;

        // Try Web Speech API first
        if ('speechSynthesis' in window) {
            window.speechSynthesis.cancel(); // Stop active audio
            const utterance = new SpeechSynthesisUtterance(text);
            utterance.lang = cleanLang;
            
            // Try to set voice matching language
            const voices = window.speechSynthesis.getVoices();
            const matchingVoice = voices.find(v => v.lang.startsWith(cleanLang));
            if (matchingVoice) utterance.voice = matchingVoice;

            utterance.onstart = () => showToast('Playing audio 🔊');
            utterance.onerror = () => fallbackGttsAudio(text, cleanLang);
            
            window.speechSynthesis.speak(utterance);
            return;
        }

        // Fallback to gTTS Python Endpoint
        fallbackGttsAudio(text, cleanLang);
    }

    async function fallbackGttsAudio(text, langCode) {
        try {
            showToast('Loading audio... 🎧');
            const res = await fetch('/api/tts', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text: text, lang: langCode })
            });

            if (res.ok) {
                const blob = await res.blob();
                const audioUrl = URL.createObjectURL(blob);
                ttsAudio.src = audioUrl;
                ttsAudio.play();
                showToast('Playing audio 🔊');
            } else {
                showToast('Text-to-speech unavailable for this language', 'error');
            }
        } catch (err) {
            console.error('gTTS playback error:', err);
            showToast('Audio playback error', 'error');
        }
    }

    // Setup Voice Input (Speech to Text)
    function setupSpeechRecognition() {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRecognition) {
            micBtn.title = 'Speech recognition not supported in this browser';
            return;
        }

        recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.interimResults = false;

        recognition.onstart = () => {
            isRecording = true;
            micBtn.classList.add('active');
            showToast('Listening... Speak now 🎤');
        };

        recognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript;
            sourceText.value = transcript;
            handleSourceTextInput();
            performTranslation(true);
        };

        recognition.onerror = (e) => {
            console.error('Speech recognition error:', e);
            showToast('Voice input error or cancelled', 'warning');
            stopVoiceInput();
        };

        recognition.onend = () => {
            stopVoiceInput();
        };
    }

    function toggleVoiceInput() {
        if (!recognition) {
            showToast('Voice input requires Google Chrome or Edge browser', 'warning');
            return;
        }

        if (isRecording) {
            recognition.stop();
            stopVoiceInput();
        } else {
            const srcLang = sourceLangSelect.value === 'auto' ? 'en-US' : sourceLangSelect.value;
            recognition.lang = srcLang;
            recognition.start();
        }
    }

    function stopVoiceInput() {
        isRecording = false;
        micBtn.classList.remove('active');
    }

    // Theme Toggle
    function toggleTheme() {
        const currentTheme = document.documentElement.getAttribute('data-theme');
        const newTheme = currentTheme === 'light' ? 'dark' : 'light';
        document.documentElement.setAttribute('data-theme', newTheme);
        localStorage.setItem('translator_theme', newTheme);
        
        themeToggle.innerHTML = newTheme === 'light' 
            ? '<i class="fa-solid fa-sun"></i>' 
            : '<i class="fa-solid fa-moon"></i>';
    }

    function loadThemePreference() {
        const saved = localStorage.getItem('translator_theme') || 'dark';
        document.documentElement.setAttribute('data-theme', saved);
        themeToggle.innerHTML = saved === 'light' 
            ? '<i class="fa-solid fa-sun"></i>' 
            : '<i class="fa-solid fa-moon"></i>';
    }

    // Translation History Management
    function getHistory() {
        return JSON.parse(localStorage.getItem('translator_history') || '[]');
    }

    function saveToHistory(srcText, tgtText, srcLang, tgtLang) {
        if (!srcText || !tgtText) return;
        let history = getHistory();
        
        // Remove duplicate if same text exists
        history = history.filter(item => item.srcText !== srcText);

        const srcName = languages[srcLang] ? languages[srcLang].name : srcLang;
        const tgtName = languages[tgtLang] ? languages[tgtLang].name : tgtLang;

        history.unshift({
            id: Date.now(),
            srcText,
            tgtText,
            srcLang: srcName,
            tgtLang: tgtName,
            timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        });

        // Limit to 25 items
        if (history.length > 25) history.pop();

        localStorage.setItem('translator_history', JSON.stringify(history));
        renderHistory();
    }

    function renderHistory() {
        const history = getHistory();
        historyCount.textContent = history.length;

        if (history.length === 0) {
            historyList.innerHTML = '<p class="empty-history">No translations recorded yet. Start typing to create history!</p>';
            return;
        }

        historyList.innerHTML = '';
        history.forEach(item => {
            const div = document.createElement('div');
            div.className = 'history-item';
            div.innerHTML = `
                <div class="history-content">
                    <span class="history-langs">${item.srcLang} ➔ ${item.tgtLang} (${item.timestamp})</span>
                    <span class="history-text"><strong>In:</strong> ${escapeHtml(item.srcText)}</span>
                    <span class="history-trans"><strong>Out:</strong> ${escapeHtml(item.tgtText)}</span>
                </div>
                <button class="tool-btn-sm use-hist-btn" title="Reuse translation">
                    <i class="fa-solid fa-arrow-up-right-from-square"></i>
                </button>
            `;

            div.querySelector('.use-hist-btn').addEventListener('click', () => {
                sourceText.value = item.srcText;
                targetText.value = item.tgtText;
                handleSourceTextInput();
                showToast('Loaded from history');
            });

            historyList.appendChild(div);
        });
    }

    function clearHistory() {
        localStorage.removeItem('translator_history');
        renderHistory();
        showToast('History cleared');
    }

    // UI Helpers
    function showLoading(show) {
        if (show) {
            loadingSpinner.classList.remove('hidden');
        } else {
            loadingSpinner.classList.add('hidden');
        }
    }

    function showToast(msg, type = 'success') {
        toastMsg.textContent = msg;
        toast.classList.remove('hidden');
        
        const icon = toast.querySelector('#toastIcon');
        if (type === 'error') {
            icon.className = 'fa-solid fa-circle-xmark';
            icon.style.color = '#ef4444';
        } else if (type === 'warning') {
            icon.className = 'fa-solid fa-triangle-exclamation';
            icon.style.color = '#f59e0b';
        } else {
            icon.className = 'fa-solid fa-circle-check';
            icon.style.color = '#10b981';
        }

        setTimeout(() => {
            toast.classList.add('hidden');
        }, 3000);
    }

    function escapeHtml(text) {
        return text.replace(/[&<>"']/g, function(m) {
            return {
                '&': '&amp;',
                '<': '&lt;',
                '>': '&gt;',
                '"': '&quot;',
                "'": '&#039;'
            }[m];
        });
    }
});
