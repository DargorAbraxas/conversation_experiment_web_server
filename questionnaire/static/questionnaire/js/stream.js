
function main() {
    URL = window.URL
    let voiceRecorder
    const chatSocket = new WebSocket(
        "ws://" + window.location.host + "/chat"
    );
    let micStream

    const answerImage = document.getElementById("answer-gif");

    // Pass the path parameter to the backend
    window.onload = function() {
        // Get microphone permission
        navigator.mediaDevices.getUserMedia({ audio: true }).then(stream => {
            stream.getAudioTracks()[0].stop();
        }).catch(err => {
            console.log(err)
        })
    }

    // Turn counter
    let turnCounter = 4;

    // Buttons
    let recordButton = document.getElementById("recordButton_back");

    // Events
    recordButton.addEventListener("click", startRecording);

    chatSocket.onclose = function(e) {
        console.error('Chat socket closed unexpectedly');
    };

    // Handler functions
    function startRecording() {
        const timeSlice = 2000; // This is 2 seconds

        recordButton.disabled = true;

        navigator.mediaDevices.getUserMedia({ audio: true }).then(stream => {
            micStream = stream
            voiceRecorder = new RecordRTCPromisesHandler(stream, {
                type: 'audio',
                mimeType: 'audio/wav',
                recorderType: RecordRTC.StereoAudioRecorder,
                timeSlice: 1000,
                numberOfAudioChannels: 1,
                desiredSampRate: 16000,
                ondataavailable: (e) => {
                    console.log("New data")
                    chatSocket.send(e);
                }
            });
            
            voiceRecorder.startRecording();
            console.log("STARTED")

        }).catch(err => {
            console.log(err);
        })
    }

    function stopRecording() {        
        voiceRecorder.stopRecording();
        // micStream.stop();
        turnCounter -= 1;
        document.getElementById("turns").innerHTML = turnCounter;
        if (turnCounter <= 0) {
            document.getElementById("turns").parentElement.remove();
        }  

        // For transcript
        const userOutField = document.getElementById("userText");
        userOutField.innerHTML = ""
        showLoadingUser()

        // For bot
        const botOutField = document.getElementById("botText");
        botOutField.innerHTML = "";
        showLoadingBot()
    }

    function showLoadingUser() {
        if(window.getComputedStyle(document.getElementById("loadingImageUser")).display == "none") {
            document.getElementById("loadingImageUser").style.display = "block"; 
        }
    }

    function hideLoadingUser() {
        if(document.getElementById("loadingImageUser").style.display == "block") { 
            document.getElementById("loadingImageUser").style.display = "none"; 
        }
    }

    function showLoadingBot() {
        if(window.getComputedStyle(document.getElementById("loadingImage")).display == "none") {
            document.getElementById("loadingImage").style.display = "block"; 
        }
    }

    function hideLoadingBot() {
        if(document.getElementById("loadingImage").style.display == "block") { 
            document.getElementById("loadingImage").style.display = "none"; 
        }
    }
    
    // Using websockets
    // This is needed to keep the connection open to receive the audio files as soon as they are created
    // and to show the sentences one by one 
    let audioFiles = []
    let isQuiet = true
    const audio = new Audio();

    // Store the responses
    let botResponse = []

    chatSocket.onmessage = function(e) {
        if (e.data instanceof Blob) {
            audioFiles.push(e.data);
            playQueued()
        } else {
            const data = JSON.parse(e.data);
            if (data.type === "turn_off") {
                stopRecording();
            };
            if (data.type === "transcription") {
                showUserTranscript(data.message);
            };
            if (data.type === "response") {
                botResponse.push({message: data.message, turn_end: data.turn_end});
            };
            if (data.type === "conversation_end") {
                endConversation();
            };
        }        
    }

    function showUserTranscript(transcription) {
        hideLoadingUser()
        const outField = document.getElementById("userText")
        outField.innerHTML = transcription
        showBotResponse({message:"", turn_end:false})
    }


    function showBotResponse(response) {
        console.log(response)
        const botOutField = document.getElementById("botText");
        botOutField.innerHTML += response.message + " ";
        botOutField.appendChild(answerImage)
        answerImage.hidden = true;
        if (!response.turn_end) {
            answerImage.hidden = false;
        }
        if (response.message === "") {
            botOutField.innerHTML = "";
            showLoadingBot()
        } else {
            hideLoadingBot()
        }
    }
    
    
    function playQueued() {
        if (audioFiles.length && isQuiet) {
            let audioFile = audioFiles.shift()
            play_audio(audioFile);
            recordButton.disabled = false;
        }
    }
    
    function play_audio(data) {
        isQuiet = false
        const blob = new Blob([data])
        const url = URL.createObjectURL(blob);
        audio.src = url;
        audio.play();
        audio.onplay = () => {
            let response = botResponse.shift()
            showBotResponse(response)
        }
        audio.onended = () => {
            isQuiet = true
            playQueued()
            answerImage.hidden = true;
        }
    }

    function endConversation() {
        recordButton.remove()

        let conversationButtonsDiv = document.getElementById("conversationButtons");
        let nextTag = document.createElement('a');
        nextTag.setAttribute('href',"/options");
        nextTag.innerText = "Continue";
        nextTag.id = "next_button"
        nextTag.className = "recordButton modeButton"
        conversationButtonsDiv.appendChild(nextTag);
        chatSocket.close();
    }
}

main();
