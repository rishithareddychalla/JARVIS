const statusText = document.getElementById('main-status');
const chatFeed = document.getElementById('chat-feed');
const body = document.body;

// Initialize Speech Recognition
let recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
recognition.lang = 'en-US';
recognition.continuous = false;
recognition.interimResults = false;

// --- EVENT HANDLERS ---

recognition.onstart = () => {
    // State: Listening (Red)
    body.className = 'state-listening';
    statusText.innerText = "LISTENING PROTOCOL ACTIVE";
};

recognition.onend = () => {
    // Only reset to standby if we aren't already processing
    if (body.className === 'state-listening') {
        resetUI();
    }
};

recognition.onresult = (event) => {
    const command = event.results[0][0].transcript;
    
    // State: Processing (Yellow/Chaotic)
    body.className = 'state-processing';
    statusText.innerText = "ANALYZING INPUT DATA...";
    addLog("YOU: " + command, "log-user");

    // Send to Python Backend
    fetch('/process_command', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command: command })
    })
    .then(res => res.json())
    .then(data => {
        // Back to Standby (Blue)
        resetUI();
        addLog("JARVIS: " + data.reply, "log-jarvis");
    })
    .catch(err => {
        resetUI();
        statusText.innerText = "CONNECTION ERROR";
    });
};

recognition.onerror = (event) => {
    statusText.innerText = "INPUT ERROR: RE-ENGAGE";
    setTimeout(resetUI, 2000);
};

// Helper function to reset state back to blue standby
function resetUI() {
    body.className = ''; // Removes listening/processing classes
    statusText.innerText = "STANDBY MODE";
}

// Helper function for chat log
function addLog(text, cls) {
    const p = document.createElement('p');
    p.innerText = text;
    p.className = cls;
    chatFeed.appendChild(p);
    chatFeed.scrollTop = chatFeed.scrollHeight;
}

// Spacebar Trigger
document.body.onkeyup = (e) => {
    if (e.code === "Space") {
        try { recognition.start(); }
        catch (e) { /* Already started */ }
    }
};