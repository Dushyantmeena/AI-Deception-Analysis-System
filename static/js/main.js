document.addEventListener('DOMContentLoaded', () => {
    const video = document.getElementById('webcam');
    const startBtn = document.getElementById('start-btn');
    const stopBtn = document.getElementById('stop-btn');
    const emotionBadge = document.getElementById('emotion-badge');
    const audioStatus = document.getElementById('audio-status');
    const confidenceScore = document.getElementById('confidence-score');
    const stressLevelBadge = document.getElementById('stress-level');
    const avgEmotionBadge = document.getElementById('avg-emotion');
    const scoreCircle = document.querySelector('.score-circle');

    let stream = null;
    let mediaRecorder = null;
    let audioChunks = [];
    let faceInterval = null;
    let audioContext = null;
    let analyser = null;
    let visualizerId = null;

    // Get CSRF token for Django POST requests
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
    const csrftoken = getCookie('csrftoken');

    // Initialize WebCam and Mic
    async function initMedia() {
        try {
            stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: true });
            video.srcObject = stream;
            
            // Setup MediaRecorder
            mediaRecorder = new MediaRecorder(stream);
            mediaRecorder.ondataavailable = e => {
                if (e.data.size > 0) audioChunks.push(e.data);
            };
            mediaRecorder.onstop = sendAudioData;

            // Setup Audio Visualizer
            setupAudioVisualizer(stream);
            
            startBtn.disabled = false;
        } catch (err) {
            console.error("Error accessing media devices.", err);
            audioStatus.textContent = "Error accessing camera/microphone. Please allow permissions.";
            audioStatus.style.color = "var(--danger-color)";
        }
    }

    function setupAudioVisualizer(stream) {
        audioContext = new (window.AudioContext || window.webkitAudioContext)();
        analyser = audioContext.createAnalyser();
        const source = audioContext.createMediaStreamSource(stream);
        source.connect(analyser);
        analyser.fftSize = 256;
        
        const canvas = document.getElementById('waveform-canvas');
        const canvasCtx = canvas.getContext('2d');
        const bufferLength = analyser.frequencyBinCount;
        const dataArray = new Uint8Array(bufferLength);
        
        // Match CSS width/height
        canvas.width = canvas.parentElement.clientWidth;
        canvas.height = canvas.parentElement.clientHeight;

        function draw() {
            if (!stream) return;
            visualizerId = requestAnimationFrame(draw);
            analyser.getByteFrequencyData(dataArray);
            
            canvasCtx.fillStyle = 'rgba(0, 0, 0, 0.2)';
            canvasCtx.fillRect(0, 0, canvas.width, canvas.height);
            
            const barWidth = (canvas.width / bufferLength) * 2.5;
            let barHeight;
            let x = 0;
            
            for(let i = 0; i < bufferLength; i++) {
                barHeight = dataArray[i] / 2;
                canvasCtx.fillStyle = `rgb(${barHeight + 100}, 130, 246)`;
                canvasCtx.fillRect(x, canvas.height - barHeight, barWidth, barHeight);
                x += barWidth + 1;
            }
        }
        draw();
    }

    function captureAndSendFrame() {
        const canvas = document.createElement('canvas');
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        canvas.getContext('2d').drawImage(video, 0, 0);
        const frameBase64 = canvas.toDataURL('image/jpeg');

        fetch('/analyze-face/', {
            method: 'POST',
            body: JSON.stringify({ image: frameBase64 }),
            headers: { 
                'Content-Type': 'application/json',
                'X-CSRFToken': csrftoken 
            }
        })
        .then(res => res.json())
        .then(data => {
            if (data.emotion) {
                emotionBadge.textContent = data.emotion;
                avgEmotionBadge.textContent = data.emotion;
                // Change color based on emotion
                if (data.emotion === 'Stress' || data.emotion === 'Fear') {
                    emotionBadge.style.background = 'var(--danger-color)';
                } else if (data.emotion === 'Happy') {
                    emotionBadge.style.background = 'var(--success-color)';
                } else {
                    emotionBadge.style.background = 'rgba(0, 0, 0, 0.6)';
                }
            }
        })
        .catch(err => console.error("Error sending frame:", err));
    }

    function sendAudioData() {
        const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
        audioChunks = []; // reset
        audioStatus.textContent = "Processing Audio...";

        const formData = new FormData();
        formData.append('audio', audioBlob, 'recording.webm');

        fetch('/analyze-audio/', {
            method: 'POST',
            body: formData,
            headers: {
                'X-CSRFToken': csrftoken
            }
        })
        .then(res => res.json())
        .then(data => {
            audioStatus.textContent = "Analysis Complete";
            fetchResult();
        })
        .catch(err => {
            console.error("Error sending audio:", err);
            audioStatus.textContent = "Error processing audio.";
        });
    }

    function fetchResult() {
        fetch('/result/')
            .then(res => res.json())
            .then(data => {
                const score = data.confidence_score;
                confidenceScore.textContent = score;
                stressLevelBadge.textContent = data.stress_level;
                
                // Color coding based on score
                let color = 'var(--accent-color)';
                if (score < 50) color = 'var(--danger-color)';
                else if (score > 80) color = 'var(--success-color)';
                
                scoreCircle.style.background = `conic-gradient(${color} ${score}%, transparent 0%)`;
                
                if (data.stress_level === 'High') {
                    stressLevelBadge.style.background = 'rgba(239, 68, 68, 0.2)';
                    stressLevelBadge.style.color = 'var(--danger-color)';
                } else {
                    stressLevelBadge.style.background = 'rgba(16, 185, 129, 0.2)';
                    stressLevelBadge.style.color = 'var(--success-color)';
                }
            })
            .catch(err => console.error("Error fetching result:", err));
    }

    // Event Listeners
    startBtn.addEventListener('click', () => {
        if (!stream) {
            initMedia();
            return;
        }
        
        // Start Analysis
        startBtn.disabled = true;
        stopBtn.disabled = false;
        audioStatus.textContent = "Recording and Analyzing...";
        audioStatus.style.color = "var(--accent-color)";
        confidenceScore.textContent = "--";
        scoreCircle.style.background = 'conic-gradient(var(--accent-color) 0%, transparent 0%)';
        
        // Face interval (every 1 second)
        faceInterval = setInterval(captureAndSendFrame, 1000);
        
        // Start audio recording
        mediaRecorder.start();
        
        // Ensure AudioContext is running
        if (audioContext.state === 'suspended') {
            audioContext.resume();
        }
    });

    stopBtn.addEventListener('click', () => {
        startBtn.disabled = false;
        stopBtn.disabled = true;
        
        // Stop face interval
        clearInterval(faceInterval);
        
        // Stop audio recording (triggers sendAudioData)
        mediaRecorder.stop();
        audioStatus.textContent = "Finalizing data...";
        audioStatus.style.color = "var(--text-color)";
    });

    // Request permissions on load
    initMedia();
});
