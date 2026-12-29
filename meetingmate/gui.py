import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from pathlib import Path
from .config import APP_NAME, WHISPER_MODEL, REPORTS_DIR
from .database import init_db, save_meeting, list_meetings, get_meeting
from .recorder import AudioRecorder
from .transcription import transcribe
from .analysis import analyse_meeting, chat_about_meeting
from .reports import export_pdf

class MeetingMateApp:
    def __init__(self):
        init_db()
        self.root = tk.Tk()
        self.root.title(APP_NAME)
        self.root.geometry("1120x760")
        self.root.minsize(900, 620)
        self.recorder = AudioRecorder()
        self.current_path = None
        self.current_transcript = ""
        self.current_summary = ""
        self.current_decisions = ""
        self.current_actions = ""
        self.current_language = ""
        self._style()
        self._build()
        self.refresh_history()

    def _style(self):
        self.root.configure(bg="#101827")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#101827")
        style.configure("TLabel", background="#101827", foreground="#e8eef8", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 20, "bold"), foreground="#ffffff")
        style.configure("Sub.TLabel", foreground="#9fb0c7")
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=8)
        style.configure("Accent.TButton", background="#27a47b", foreground="white")
        style.map("Accent.TButton", background=[("active", "#208663")])
        style.configure("TNotebook", background="#101827", borderwidth=0)
        style.configure("TNotebook.Tab", padding=(14, 8), background="#1d2a3d", foreground="#e8eef8")
        style.map("TNotebook.Tab", background=[("selected", "#27415a")])
        style.configure("Treeview", background="#172438", foreground="#e8eef8",
                        fieldbackground="#172438", rowheight=28)
        style.configure("Treeview.Heading", background="#263950", foreground="white")

    def _build(self):
        top = ttk.Frame(self.root, padding=(22, 18))
        top.pack(fill="x")
        ttk.Label(top, text="MeetingMate AI", style="Header.TLabel").pack(anchor="w")
        ttk.Label(top, text="Your desktop meeting recorder, transcription assistant and AI secretary",
                  style="Sub.TLabel").pack(anchor="w", pady=(3, 0))
        body = ttk.Frame(self.root, padding=(18, 0, 18, 18))
        body.pack(fill="both", expand=True)
        left = ttk.Frame(body, padding=12)
        left.pack(side="left", fill="y")
        right = ttk.Frame(body, padding=(12, 0, 0, 0))
        right.pack(side="left", fill="both", expand=True)
        ttk.Label(left, text="MEETING WORKSPACE").pack(anchor="w", pady=(0, 8))
        ttk.Button(left, text="●  Start microphone recording", style="Accent.TButton",
                   command=self.start_recording).pack(fill="x", pady=3)
        ttk.Button(left, text="■  Stop recording", command=self.stop_recording).pack(fill="x", pady=3)
        ttk.Button(left, text="Upload audio / video", command=self.upload_file).pack(fill="x", pady=3)
        ttk.Button(left, text="Transcribe & analyse", command=self.process_current).pack(fill="x", pady=3)
        ttk.Separator(left).pack(fill="x", pady=12)
        ttk.Label(left, text="MEETING HISTORY").pack(anchor="w", pady=(0, 5))
        self.history = ttk.Treeview(left, columns=("date",), show="tree headings", height=15)
        self.history.heading("#0", text="Meeting")
        self.history.heading("date", text="Date")
        self.history.column("#0", width=165)
        self.history.column("date", width=125)
        self.history.pack(fill="both", expand=True)
        self.history.bind("<<TreeviewSelect>>", self.open_history)
        ttk.Button(left, text="Refresh history", command=self.refresh_history).pack(fill="x", pady=(8, 0))
        self.status = tk.StringVar(value="Ready. Start recording or upload an audio/video file.")
        ttk.Label(right, textvariable=self.status, style="Sub.TLabel").pack(anchor="w", pady=(0, 8))
        self.title_var = tk.StringVar(value="Untitled meeting")
        title_row = ttk.Frame(right)
        title_row.pack(fill="x", pady=(0, 8))
        ttk.Label(title_row, text="Meeting title:").pack(side="left")
        ttk.Entry(title_row, textvariable=self.title_var).pack(side="left", fill="x", expand=True, padx=8)
        self.tabs = ttk.Notebook(right)
        self.tabs.pack(fill="both", expand=True)
        self.transcript_box = self._text_tab("Transcript")
        self.summary_box = self._text_tab("AI Summary")
        self.decisions_box = self._text_tab("Decisions")
        self.actions_box = self._text_tab("Action Items")
        self.chat_tab = ttk.Frame(self.tabs, padding=10)
        self.tabs.add(self.chat_tab, text="Ask about meeting")
        ttk.Label(self.chat_tab, text="Ask questions about the currently loaded meeting transcript.").pack(anchor="w")
        self.chat_log = tk.Text(self.chat_tab, wrap="word", bg="#172438", fg="#e8eef8",
                                insertbackground="white", relief="flat", padx=10, pady=10)
        self.chat_log.pack(fill="both", expand=True, pady=8)
        qrow = ttk.Frame(self.chat_tab)
        qrow.pack(fill="x")
        self.question = tk.StringVar()
        ttk.Entry(qrow, textvariable=self.question).pack(side="left", fill="x", expand=True)
        ttk.Button(qrow, text="Ask", command=self.ask_question).pack(side="left", padx=6)
        bottom = ttk.Frame(right)
        bottom.pack(fill="x", pady=(10, 0))
        ttk.Button(bottom, text="Save meeting", command=self.save_current).pack(side="left")
        ttk.Button(bottom, text="Export PDF report", style="Accent.TButton",
                   command=self.export_report).pack(side="left", padx=8)
        ttk.Button(bottom, text="Clear workspace", command=self.clear).pack(side="right")

    def _text_tab(self, name):
        frame = ttk.Frame(self.tabs, padding=8)
        self.tabs.add(frame, text=name)
        box = tk.Text(frame, wrap="word", bg="#172438", fg="#e8eef8",
                      insertbackground="white", relief="flat", padx=12, pady=12,
                      font=("Segoe UI", 10))
        scroll = ttk.Scrollbar(frame, command=box.yview)
        box.configure(yscrollcommand=scroll.set)
        box.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        return box

    def _set(self, box, value):
        box.delete("1.0", "end")
        box.insert("1.0", value or "")

    def _get(self, box):
        return box.get("1.0", "end").strip()

    def start_recording(self):
        try:
            path = self.recorder.start()
            self.current_path = path
            self.status.set(f"Recording microphone… saved to {path}")
        except Exception as exc:
            messagebox.showerror("Recording error", str(exc))

    def stop_recording(self):
        try:
            path = self.recorder.stop()
            if path:
                self.current_path = path
                self.status.set(f"Recording saved: {path}. Click Transcribe & analyse.")
            else:
                messagebox.showinfo("Recorder", "No recording is currently running.")
        except Exception as exc:
            messagebox.showerror("Recording error", str(exc))

    def upload_file(self):
        path = filedialog.askopenfilename(
            title="Choose meeting recording",
            filetypes=[("Audio / video", "*.wav *.mp3 *.m4a *.flac *.ogg *.mp4 *.mov *.mkv *.avi"),
                       ("All files", "*.*")])
        if path:
            self.current_path = Path(path)
            self.status.set(f"Selected: {path}")

    def process_current(self):
        if not self.current_path:
            messagebox.showwarning("No recording", "Record a meeting or upload an audio/video file first.")
            return
        self.status.set("Transcribing and analysing… this can take a while on the first run.")
        def work():
            try:
                transcript, language = transcribe(self.current_path, WHISPER_MODEL)
                summary, decisions, actions = analyse_meeting(transcript)
                self.root.after(0, lambda: self._processed(transcript, language, summary, decisions, actions))
            except Exception as exc:
                self.root.after(0, lambda: self._error(exc))
        threading.Thread(target=work, daemon=True).start()

    def _processed(self, transcript, language, summary, decisions, actions):
        self.current_transcript, self.current_language = transcript, language
        self.current_summary, self.current_decisions, self.current_actions = summary, decisions, actions
        self._set(self.transcript_box, transcript)
        self._set(self.summary_box, summary)
        self._set(self.decisions_box, decisions)
        self._set(self.actions_box, actions)
        self.status.set(f"Analysis complete. Detected language: {language}. Review and save the meeting.")
        self.tabs.select(1)

    def _error(self, exc):
        self.status.set("Processing failed.")
        messagebox.showerror("Processing error", str(exc))

    def save_current(self):
        if not self.current_transcript:
            messagebox.showwarning("Nothing to save", "Process a recording first.")
            return
        meeting_id = save_meeting(self.title_var.get().strip() or "Untitled meeting",
                                  self.current_path, self.current_transcript,
                                  self._get(self.summary_box), self._get(self.decisions_box),
                                  self._get(self.actions_box), self.current_language)
        self.status.set(f"Meeting saved to local history (ID {meeting_id}).")
        self.refresh_history()

    def refresh_history(self):
        for item in self.history.get_children():
            self.history.delete(item)
        for row in list_meetings():
            self.history.insert("", "end", iid=str(row["id"]),
                                text=row["title"], values=(row["created_at"][:16],))

    def open_history(self, _event=None):
        selected = self.history.selection()
        if not selected:
            return
        row = get_meeting(int(selected[0]))
        if not row:
            return
        self.title_var.set(row["title"])
        self.current_transcript = row["transcript"] or ""
        self.current_language = row["language"] or ""
        self.current_summary = row["summary"] or ""
        self.current_decisions = row["decisions"] or ""
        self.current_actions = row["action_items"] or ""
        self._set(self.transcript_box, self.current_transcript)
        self._set(self.summary_box, self.current_summary)
        self._set(self.decisions_box, self.current_decisions)
        self._set(self.actions_box, self.current_actions)
        self.status.set(f"Loaded saved meeting #{row['id']}.")

    def ask_question(self):
        question = self.question.get().strip()
        if not question:
            return
        if not self.current_transcript:
            messagebox.showwarning("No transcript", "Load or process a meeting first.")
            return
        self.chat_log.insert("end", f"\nYou: {question}\n")
        self.question.set("")
        def work():
            try:
                answer = chat_about_meeting(self.current_transcript, question)
                self.root.after(0, lambda: self.chat_log.insert("end", f"MeetingMate AI: {answer}\n"))
            except Exception as exc:
                self.root.after(0, lambda: self.chat_log.insert("end", f"Error: {exc}\n"))
        threading.Thread(target=work, daemon=True).start()

    def export_report(self):
        transcript = self._get(self.transcript_box)
        if not transcript:
            messagebox.showwarning("No meeting", "There is no transcript to export.")
            return
        path = export_pdf(self.title_var.get(), transcript, self._get(self.summary_box),
                          self._get(self.decisions_box), self._get(self.actions_box))
        self.status.set(f"PDF report exported: {path}")
        messagebox.showinfo("PDF exported", f"Report saved to:\n{path}")

    def clear(self):
        self.current_path = None
        self.current_transcript = ""
        self.current_summary = ""
        self.current_decisions = ""
        self.current_actions = ""
        for box in (self.transcript_box, self.summary_box, self.decisions_box, self.actions_box):
            self._set(box, "")
        self.title_var.set("Untitled meeting")
        self.status.set("Workspace cleared.")

    def run(self):
        self.root.mainloop()
