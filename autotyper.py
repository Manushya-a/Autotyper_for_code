import time
import sys
import platform
import tkinter as tk
from tkinter import ttk, messagebox

try:
	import pyautogui
	import pyperclip
except ImportError:
	print("Missing dependencies. Please run: pip install -r requirements.txt", file=sys.stderr)
	sys.exit(1)


pyautogui.FAILSAFE = True  # Move mouse to top-left corner to abort


def get_paste_modifier() -> str:
	# On macOS, the paste modifier is 'command', otherwise use 'ctrl'
	return 'command' if platform.system().lower() == 'darwin' else 'ctrl'


def normalize_newlines(text: str) -> str:
	# Convert Windows and old Mac line endings to Unix-style newlines
	text = text.replace('\r\n', '\n').replace('\r', '\n')
	return text


def start_typing(code: str, use_paste: bool, per_char_interval: float, replace_tabs: bool, spaces_per_tab: int) -> None:
	if use_paste:
		# Clipboard/paste path: copy first, slight delay, then paste hotkey
		pyperclip.copy(code)
		time.sleep(0.12)
		pyautogui.hotkey(get_paste_modifier(), 'v')
	else:
		# Typing path: normalize newlines and optionally convert tabs to spaces
		code_to_type = normalize_newlines(code)
		if replace_tabs:
			code_to_type = code_to_type.replace('\t', ' ' * max(1, int(spaces_per_tab)))
		# Type line-by-line to preserve newlines and reduce garbling
		lines = code_to_type.split('\n')
		for i, line in enumerate(lines):
			pyautogui.write(line, interval=per_char_interval)
			# Press Enter after each line except possibly the last if original didn't end with newline
			if i < len(lines) - 1 or code_to_type.endswith('\n'):
				pyautogui.press('enter')


class AutoTyperApp:
	def __init__(self, master: tk.Tk) -> None:
		self.master = master
		self.master.title("AutoTyper for Code")
		self.master.geometry("820x560")
		self.master.minsize(720, 480)

		self._build_ui()

	def _build_ui(self) -> None:
		# Instructions
		instructions = (
			"1) Paste or type your code below.\n"
			"2) Click 'Start Typing'.\n"
			"3) You will have a few seconds to select the target input field.\n"
			"Tip: Move mouse to the top-left corner to ABORT typing."
		)
		lbl_instructions = ttk.Label(self.master, text=instructions, justify=tk.LEFT)
		lbl_instructions.pack(anchor=tk.W, padx=12, pady=(12, 6))

		# Text area with scrollbar
		frame_text = ttk.Frame(self.master)
		frame_text.pack(fill=tk.BOTH, expand=True, padx=12, pady=6)

		scrollbar = ttk.Scrollbar(frame_text, orient=tk.VERTICAL)
		self.txt_code = tk.Text(frame_text, wrap=tk.NONE, undo=True)
		self.txt_code.configure(font=("Consolas", 11))
		self.txt_code.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
		scrollbar.config(command=self.txt_code.yview)
		self.txt_code.config(yscrollcommand=scrollbar.set)
		scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

		# Options
		frame_opts = ttk.Frame(self.master)
		frame_opts.pack(fill=tk.X, padx=12, pady=6)

		# Delay seconds
		lbl_delay = ttk.Label(frame_opts, text="Delay before typing (seconds):")
		lbl_delay.grid(row=0, column=0, sticky=tk.W, padx=(0, 8))
		self.var_delay = tk.StringVar(value="5")
		self.ent_delay = ttk.Entry(frame_opts, textvariable=self.var_delay, width=8)
		self.ent_delay.grid(row=0, column=1, sticky=tk.W)

		# Typing method
		self.var_method = tk.StringVar(value="paste")
		rb_paste = ttk.Radiobutton(frame_opts, text="Paste (fast, preserves formatting)", value="paste", variable=self.var_method)
		rb_type = ttk.Radiobutton(frame_opts, text="Type character-by-character", value="type", variable=self.var_method)
		rb_paste.grid(row=0, column=2, padx=(16, 8))
		rb_type.grid(row=0, column=3, padx=(0, 8))

		# Per-char interval
		lbl_interval = ttk.Label(frame_opts, text="Per-char interval (seconds):")
		lbl_interval.grid(row=1, column=0, sticky=tk.W, padx=(0, 8), pady=(8, 0))
		self.var_interval = tk.StringVar(value="0.01")
		self.ent_interval = ttk.Entry(frame_opts, textvariable=self.var_interval, width=8)
		self.ent_interval.grid(row=1, column=1, sticky=tk.W, pady=(8, 0))

		# Tabs to spaces option (applies to typing mode only)
		self.var_tabs_to_spaces = tk.BooleanVar(value=False)
		chk_tabs = ttk.Checkbutton(frame_opts, text="Replace tabs with spaces when typing", variable=self.var_tabs_to_spaces)
		chk_tabs.grid(row=1, column=2, sticky=tk.W, padx=(16, 8), pady=(8, 0))

		self.var_spaces_per_tab = tk.StringVar(value="4")
		lbl_spaces = ttk.Label(frame_opts, text="Spaces per tab:")
		lbl_spaces.grid(row=1, column=3, sticky=tk.E, padx=(0, 6), pady=(8, 0))
		self.ent_spaces = ttk.Entry(frame_opts, textvariable=self.var_spaces_per_tab, width=4)
		self.ent_spaces.grid(row=1, column=4, sticky=tk.W, pady=(8, 0))

		# Minimize during countdown
		self.var_minimize = tk.BooleanVar(value=True)
		chk_min = ttk.Checkbutton(frame_opts, text="Minimize during countdown", variable=self.var_minimize)
		chk_min.grid(row=2, column=0, sticky=tk.W, padx=(0, 8), pady=(8, 0))

		# Countdown label
		self.var_countdown = tk.StringVar(value="Ready")
		lbl_countdown = ttk.Label(self.master, textvariable=self.var_countdown)
		lbl_countdown.pack(anchor=tk.W, padx=12, pady=(0, 6))

		# Action buttons
		frame_actions = ttk.Frame(self.master)
		frame_actions.pack(fill=tk.X, padx=12, pady=12)
		btn_start = ttk.Button(frame_actions, text="Start Typing", command=self.on_start)
		btn_start.pack(side=tk.LEFT)
		btn_quit = ttk.Button(frame_actions, text="Quit", command=self.master.destroy)
		btn_quit.pack(side=tk.RIGHT)

		for i in range(5):
			frame_opts.grid_columnconfigure(i, weight=1)

	def on_start(self) -> None:
		code = self.txt_code.get("1.0", tk.END)
		if not code.strip():
			messagebox.showwarning("AutoTyper", "Please enter or paste some code first.")
			return

		try:
			delay_seconds = float(self.var_delay.get())
		except ValueError:
			messagebox.showerror("AutoTyper", "Delay must be a number.")
			return

		try:
			per_char_interval = float(self.var_interval.get())
		except ValueError:
			messagebox.showerror("AutoTyper", "Per-char interval must be a number.")
			return

		use_paste = self.var_method.get() == "paste"

		# Validate spaces per tab if needed
		spaces_per_tab = 4
		try:
			spaces_per_tab = int(self.var_spaces_per_tab.get())
		except ValueError:
			spaces_per_tab = 4

		# Guard in case var_minimize is missing in older sessions
		if getattr(self, 'var_minimize', None) and self.var_minimize.get():
			self.master.iconify()

		self.var_countdown.set(f"Starting in {delay_seconds:.1f}s... Switch to the target input field.")
		self.master.update_idletasks()

		# Non-blocking countdown with after()
		self._perform_countdown(int(max(0, round(delay_seconds))))

		# Schedule the typing after the delay
		self.master.after(
			int((delay_seconds) * 1000),
			lambda: self._do_typing(code, use_paste, per_char_interval, self.var_tabs_to_spaces.get(), spaces_per_tab),
		)

	def _perform_countdown(self, seconds_left: int) -> None:
		if seconds_left <= 0:
			self.var_countdown.set("Typing now...")
			return
		self.var_countdown.set(f"Starting in {seconds_left}s... Switch to the target input field.")
		self.master.after(1000, lambda: self._perform_countdown(seconds_left - 1))

	def _do_typing(self, code: str, use_paste: bool, per_char_interval: float, replace_tabs: bool, spaces_per_tab: int) -> None:
		try:
			start_typing(code, use_paste, per_char_interval, replace_tabs, spaces_per_tab)
			self.var_countdown.set("Typing complete.")
			try:
				self.master.deiconify()
			except Exception:
				pass
		except pyautogui.FailSafeException:
			self.var_countdown.set("Aborted by user (fail-safe triggered).")
			try:
				self.master.deiconify()
			except Exception:
				pass
		except Exception as exc:
			self.var_countdown.set(f"Error during typing: {exc}")
			try:
				self.master.deiconify()
			except Exception:
				pass


def main() -> None:
	root = tk.Tk()
	# Use ttk theme if available
	try:
		style = ttk.Style(root)
		if platform.system().lower() == 'windows':
			style.theme_use('vista')
		else:
			style.theme_use(style.theme_use())
	except Exception:
		pass
	app = AutoTyperApp(root)
	root.mainloop()


if __name__ == "__main__":
	main() 