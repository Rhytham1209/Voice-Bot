// client.js

// Destructure the LivekitClient functions we need from the global window object
const { Room, RoomEvent, createLocalAudioTrack } = window.LivekitClient;

// Get the HTML elements
const connectButton = document.getElementById('connectBtn');
const transcriptDiv = document.getElementById('transcript');
const botAudioEl = document.getElementById('bot-audio'); // Get the new audio element

// --- State Management ---
let room;
let isConnected = false;
let recognition; // Keep a reference to the recognition object

// --- Core Functions ---

/**
 * Connects to the LiveKit room and sets up listeners.
 */
const connectToRoom = async () => {
    transcriptDiv.textContent = 'Connecting...';
    connectButton.disabled = true;

    try {
        // Fetch the access token from our server
        const response = await fetch('/get-token');
        if (!response.ok) {
            throw new Error(`Server returned an error: ${response.statusText}`);
        }
        const { token, url } = await response.json();

        // Create a new Room instance
        room = new Room();

        // Set up event listeners for the room
        room.on(RoomEvent.TrackSubscribed, handleTrackSubscribed); // This will handle the bot's audio
        room.on(RoomEvent.Disconnected, handleDisconnect);

        // Connect to the room with the token and URL
        await room.connect(url, token);

        // Once connected, publish the user's microphone audio
        const localTrack = await createLocalAudioTrack();
        await room.localParticipant.publishTrack(localTrack);

        // Update UI to show connected status
        isConnected = true;
        transcriptDiv.textContent = 'Connected! Speak to the bot.';
        connectButton.textContent = 'Disconnect';
        connectButton.disabled = false;

        // Start listening for user speech
        startRecognition();

    } catch (error) {
        console.error('Failed to connect to LiveKit room:', error);
        transcriptDiv.textContent = `Error: ${error.message}. Check the console (F12).`;
        connectButton.disabled = false;
    }
};

/**
 * Handles incoming audio tracks from other participants (the bot).
 * @param {RemoteTrack} track - The audio track from the bot.
 */
const handleTrackSubscribed = (track) => {
    if (track.kind === 'audio') {
        console.log("Attaching bot's audio track to the dedicated audio element.");
        // Attach the track's media stream to our existing <audio> element
        track.attach(botAudioEl);
    }
};

/**
 * Cleans up and resets the UI when disconnected.
 */
const handleDisconnect = () => {
    console.log('Disconnected from the room.');
    if (recognition) {
        recognition.stop(); // Stop listening when disconnected
    }
    isConnected = false;
    transcriptDiv.textContent = 'Disconnected.';
    connectButton.textContent = 'Connect and Talk';
    connectButton.disabled = false;
    room = null; // Clear the room object
};


// --- Speech Recognition to show user what they're saying ---
function startRecognition() {
    if ("webkitSpeechRecognition" in window) {
        recognition = new webkitSpeechRecognition();
        recognition.continuous = true;
        recognition.interimResults = true;
        recognition.lang = "en-US";

        recognition.onresult = (event) => {
            let interim_transcript = "";
            let final_transcript = "";
            for (let i = event.resultIndex; i < event.results.length; ++i) {
                const transcript = event.results[i][0].transcript;
                if (event.results[i].isFinal) {
                    final_transcript += transcript;
                } else {
                    interim_transcript += transcript;
                }
            }
            // Display the live transcript
            transcriptDiv.innerHTML = `<i>${interim_transcript}</i><b>${final_transcript}</b>`;
        };

        recognition.onerror = (event) => {
            console.error("Speech recognition error:", event.error);
        };

        recognition.start();
    } else {
        transcriptDiv.textContent = "Speech recognition is not supported in this browser.";
    }
}


// --- Event Listener ---

// Main button to connect or disconnect
connectButton.addEventListener('click', () => {
    if (isConnected) {
        room.disconnect();
    } else {
        connectToRoom();
    }
});
