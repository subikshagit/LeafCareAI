import json

import streamlit as st
import streamlit.components.v1 as components


def render_speech_controls(
    text: str,
    *,
    autoplay: bool = False,
    muted: bool = False,
    language: str = "en",
) -> None:
    if muted:
        text = ""
    encoded_text = json.dumps(text).replace("</", "<\\/")
    autoplay_value = "true" if autoplay and text else "false"
    locale = "ta-IN" if language == "ta" else "en-US"

    components.html(
        f"""
        <div class="voice-player" role="group" aria-label="Speech playback controls">
          <button id="speak" type="button" aria-label="Read response aloud">🔊 Read aloud</button>
          <button id="pause" type="button" aria-label="Pause speech">Pause</button>
          <button id="resume" type="button" aria-label="Resume speech">Resume</button>
          <button id="stop" type="button" aria-label="Stop speech">Stop</button>
          <span id="status" aria-live="polite"></span>
        </div>
        <style>
          body{{margin:0;font:13px Arial,sans-serif}}
          .voice-player{{display:flex;align-items:center;gap:6px;flex-wrap:wrap}}
          button{{border:1px solid #c9d9cc;border-radius:16px;background:#f5faf5;color:#17452e;
            padding:6px 11px;font-weight:600;cursor:pointer}}
          button:hover{{background:#e5f1e7}}
          #status{{color:#526b5a;font-size:12px}}
        </style>
        <script>
          const responseText = {encoded_text};
          const autoPlay = {autoplay_value};
          const voiceLanguage = {json.dumps(locale)};
          let utterance = null;
          const status = document.getElementById("status");
          if (!responseText && "speechSynthesis" in window) {{
            window.speechSynthesis.cancel();
          }}
          function playResponse() {{
            if (!responseText) {{
              status.textContent = "Speech is muted.";
              return;
            }}
            if (!("speechSynthesis" in window)) {{
              status.textContent = "Speech playback is not supported in this browser.";
              return;
            }}
            window.speechSynthesis.cancel();
            utterance = new SpeechSynthesisUtterance(responseText);
            utterance.lang = voiceLanguage;
            utterance.onend = () => status.textContent = "Playback finished.";
            utterance.onerror = () => status.textContent = "Could not play speech. Try Read aloud.";
            status.textContent = "Speaking…";
            window.speechSynthesis.speak(utterance);
          }}
          document.getElementById("speak").addEventListener("click", playResponse);
          document.getElementById("pause").addEventListener("click", () => {{
            if ("speechSynthesis" in window && window.speechSynthesis.speaking) {{
              window.speechSynthesis.pause();
              status.textContent = "Paused.";
            }}
          }});
          document.getElementById("resume").addEventListener("click", () => {{
            if ("speechSynthesis" in window && window.speechSynthesis.paused) {{
              window.speechSynthesis.resume();
              status.textContent = "Speaking…";
            }}
          }});
          document.getElementById("stop").addEventListener("click", () => {{
            if ("speechSynthesis" in window) window.speechSynthesis.cancel();
            status.textContent = "Stopped.";
          }});
          if (autoPlay) playResponse();
        </script>
        """,
        height=42,
        scrolling=False,
    )
