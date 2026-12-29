# Hindi Mystery Documentary AI

यह शुरुआती Python प्रोजेक्ट हिंदी narration से एक साधारण 16:9 documentary video बनाता है।

## क्या चाहिए
- Python 3.10 या नया
- इंटरनेट (Hindi AI voice बनाने के लिए `edge-tts`)
- कम से कम एक JPG/PNG/WebP तस्वीर
- वैकल्पिक: `assets/music/background.mp3`

## Setup (Windows)
1. Python इंस्टॉल करें: https://www.python.org/downloads/
2. इस प्रोजेक्ट फोल्डर में Terminal/PowerShell खोलें।
3. Virtual environment बनाएँ:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
4. Packages इंस्टॉल करें:
   ```powershell
   pip install -r requirements.txt
   ```
5. अपनी हिंदी स्क्रिप्ट `script.txt` में लिखें।
6. documentary से संबंधित अपनी या अनुमति-प्राप्त तस्वीरें `assets/images/` में रखें।
7. वैकल्पिक background music को `assets/music/background.mp3` नाम से रखें।
8. चलाएँ:
   ```powershell
   python main.py
   ```

## Output
- `output/documentary.mp4` — तैयार वीडियो
- `output/voiceover.mp3` — हिंदी voice-over
- `output/subtitles.srt` — अनुमानित subtitle timings

## Voice बदलना
`main.py` में `VOICE` बदलें:
- `hi-IN-MadhurNeural` — Hindi male voice
- `hi-IN-SwaraNeural` — Hindi female voice

## ध्यान दें
- यह starter automation है: स्क्रिप्ट, तस्वीरें और music आप उपलब्ध कराते हैं; narration और video assembly अपने-आप होती है।
- Subtitle timing अनुमानित है; publish करने से पहले उसे जाँचें।
- केवल अपनी, public-domain या उचित लाइसेंस वाली तस्वीरें और संगीत इस्तेमाल करें।
- किसी घटना को documentary में शामिल करते समय विश्वसनीय स्रोतों से तथ्य जाँचें। अपुष्ट दावों को तथ्य की तरह न दिखाएँ.
- Voice service के काम करने के लिए इंटरनेट जरूरी है.
