## AutoTyper for Code

A simple Python GUI to paste/type code into any focused input field after a short delay.

### Setup

1. Install Python 3.9+.
2. Install dependencies:
   ```powershell
   python -m pip install -r requirements.txt
   ```

### Usage

1. Run the app:
   ```powershell
   python autotyper.py
   ```
2. Paste or type your code into the text area.
3. Set the delay, choose an input method, optionally adjust per-character interval.
4. Click "Start Typing", then quickly select the target input field.

### Notes

- Paste preserves formatting better than simulated typing, especially for multi-line code.
- On macOS, the app uses Command+V automatically for paste; on Windows/Linux it uses Ctrl+V.

### Tips

- Abort anytime by moving the mouse to the top-left corner (PyAutoGUI fail-safe).
- Keep "Minimize during countdown" enabled to avoid stealing focus. 