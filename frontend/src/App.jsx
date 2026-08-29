import { useState, useEffect } from "react";
import "./App.css";

const API_URL = "http://localhost:8000";

const LANGUAGE_OPTIONS = [
  { code: "en", name: "English", speechCode: "en-IN" },
  { code: "hi", name: "Hindi", speechCode: "hi-IN" },
  { code: "bn", name: "Bengali", speechCode: "bn-IN" },
  { code: "gu", name: "Gujarati", speechCode: "gu-IN" },
  { code: "mr", name: "Marathi", speechCode: "mr-IN" },
  { code: "ta", name: "Tamil", speechCode: "ta-IN" },
  { code: "te", name: "Telugu", speechCode: "te-IN" },
  { code: "kn", name: "Kannada", speechCode: "kn-IN" },
  { code: "ml", name: "Malayalam", speechCode: "ml-IN" },
  { code: "pa", name: "Punjabi", speechCode: "pa-IN" },
];

function App() {
  const [text, setText] = useState("");
  const [sourceLanguage, setSourceLanguage] = useState("en");
  const [targetLanguage, setTargetLanguage] = useState("hi");
  const [translatedText, setTranslatedText] = useState("");

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Voice states
  const [isListening, setIsListening] = useState(false);
  const [speechSupported, setSpeechSupported] = useState(true);

  const [recognition, setRecognition] = useState(null);

  /*
   * Initialize browser speech recognition.
   */
  useEffect(() => {
    const SpeechRecognition =
      window.SpeechRecognition ||
      window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
      setSpeechSupported(false);
      return;
    }

    const recognitionInstance = new SpeechRecognition();

    recognitionInstance.continuous = false;
    recognitionInstance.interimResults = true;
    recognitionInstance.lang = "en-IN";

    recognitionInstance.onstart = () => {
      setIsListening(true);
      setError("");
    };

    recognitionInstance.onend = () => {
      setIsListening(false);
    };

    recognitionInstance.onerror = (event) => {
      setIsListening(false);

      if (event.error === "not-allowed") {
        setError(
          "Microphone permission was denied. Please allow microphone access."
        );
      } else if (event.error === "no-speech") {
        setError("No speech detected. Please try again.");
      } else {
        setError(`Speech recognition error: ${event.error}`);
      }
    };

    recognitionInstance.onresult = (event) => {
      let finalTranscript = "";
      let interimTranscript = "";

      for (
        let i = event.resultIndex;
        i < event.results.length;
        i++
      ) {
        const transcript =
          event.results[i][0].transcript;

        if (event.results[i].isFinal) {
          finalTranscript += transcript;
        } else {
          interimTranscript += transcript;
        }
      }

      if (finalTranscript) {
        setText((previous) => {
          if (previous.trim()) {
            return `${previous} ${finalTranscript}`.trim();
          }

          return finalTranscript.trim();
        });
      } else if (interimTranscript) {
        setText(interimTranscript);
      }
    };

    setRecognition(recognitionInstance);

    return () => {
      recognitionInstance.stop();
    };
  }, []);

  /*
   * Update speech recognition language
   * whenever source language changes.
   */
  useEffect(() => {
    if (!recognition) {
      return;
    }

    const language = LANGUAGE_OPTIONS.find(
      (item) => item.code === sourceLanguage
    );

    recognition.lang = language?.speechCode || "en-IN";
  }, [sourceLanguage, recognition]);

  /*
   * Start / stop microphone.
   */
  const toggleListening = () => {
    if (!recognition) {
      setError(
        "Speech recognition is not supported by this browser."
      );
      return;
    }

    if (isListening) {
      recognition.stop();
      setIsListening(false);
      return;
    }

    setError("");

    try {
      recognition.start();
    } catch (err) {
      console.error("Speech recognition error:", err);
    }
  };

  /*
   * Translate text using existing backend.
   */
  const translateText = async () => {
    if (!text.trim()) {
      setError("Please enter text or use the microphone.");
      return;
    }

    setLoading(true);
    setError("");
    setTranslatedText("");

    try {
      const response = await fetch(
        `${API_URL}/api/v1/translate/`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            source_language: sourceLanguage,
            target_language: targetLanguage,
            text: text.trim(),
          }),
        }
      );

      if (!response.ok) {
        throw new Error(
          `Translation failed (${response.status})`
        );
      }

      const data = await response.json();

      setTranslatedText(data.translated_text);
    } catch (err) {
      console.error(err);
      setError(err.message || "Translation failed.");
    } finally {
      setLoading(false);
    }
  };

  /*
   * Speak translated text.
   */
  const speakTranslation = () => {
    if (!translatedText.trim()) {
      return;
    }

    if (!("speechSynthesis" in window)) {
      setError(
        "Text-to-speech is not supported by this browser."
      );
      return;
    }

    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(
      translatedText
    );

    const language = LANGUAGE_OPTIONS.find(
      (item) => item.code === targetLanguage
    );

    utterance.lang = language?.speechCode || "en-IN";
    utterance.rate = 0.9;
    utterance.pitch = 1;

    window.speechSynthesis.speak(utterance);
  };

  /*
   * Stop current voice output.
   */
  const stopSpeaking = () => {
    if ("speechSynthesis" in window) {
      window.speechSynthesis.cancel();
    }
  };

  const getLanguageName = (code) => {
    return (
      LANGUAGE_OPTIONS.find(
        (language) => language.code === code
      )?.name || code
    );
  };

  return (
    <div className="container">
      <h1>BharatVaani</h1>

      <p>Indian Language Translation Platform</p>

      <div className="language-row">
        <select
          value={sourceLanguage}
          onChange={(e) => {
            setSourceLanguage(e.target.value);
            setText("");
            setTranslatedText("");
          }}
        >
          {LANGUAGE_OPTIONS.map((language) => (
            <option
              key={language.code}
              value={language.code}
            >
              {language.name}
            </option>
          ))}
        </select>

        <span>→</span>

        <select
          value={targetLanguage}
          onChange={(e) => {
            setTargetLanguage(e.target.value);
            setTranslatedText("");
          }}
        >
          {LANGUAGE_OPTIONS.map((language) => (
            <option
              key={language.code}
              value={language.code}
            >
              {language.name}
            </option>
          ))}
        </select>
      </div>

      <div className="input-section">
        <textarea
          placeholder="Enter text or use the microphone..."
          value={text}
          onChange={(e) => setText(e.target.value)}
        />

        <div className="voice-controls">
          {speechSupported ? (
            <button
              className={
                isListening
                  ? "mic-button listening"
                  : "mic-button"
              }
              onClick={toggleListening}
            >
              {isListening
                ? "🔴 Stop Listening"
                : "🎤 Speak"}
            </button>
          ) : (
            <p className="warning">
              Speech recognition is not supported by this browser.
            </p>
          )}

          <button
            onClick={translateText}
            disabled={loading}
          >
            {loading ? "Translating..." : "Translate"}
          </button>
        </div>
      </div>

      {isListening && (
        <div className="listening-status">
          🎙️ Listening in{" "}
          <strong>
            {getLanguageName(sourceLanguage)}
          </strong>
          ...
        </div>
      )}

      {error && (
        <div className="error">
          {error}
        </div>
      )}

      {translatedText && (
        <div className="result">
          <h2>Translation</h2>

          <p>{translatedText}</p>

          <div className="audio-controls">
            <button onClick={speakTranslation}>
              🔊 Listen
            </button>

            <button onClick={stopSpeaking}>
              ⏹ Stop
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
