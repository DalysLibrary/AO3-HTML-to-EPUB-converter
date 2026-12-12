#!/usr/bin/env python3
"""AO3 File Converter: beginner-friendly batch GUI and command-line entry point."""
from __future__ import annotations

import argparse
import queue
import sys
import threading
from pathlib import Path

from ao3_formats import (
    SUPPORTED_FORMATS,
    FormatResult,
    convert_one,
    find_html_files,
    normalize_formats,
    optional_engine_available,
)

APP_NAME = "AO3 File Converter"
APP_VERSION = "Test Build 4"


def run_batch(
    input_dir: Path,
    output_dir: Path,
    formats: tuple[str, ...],
    *,
    overwrite: bool = False,
    recursive: bool = False,
    on_result=None,
    on_progress=None,
    cancelled=None,
) -> tuple[int, int, int]:
    files = find_html_files(input_dir, recursive)
    converted = skipped = failed = 0
    total_jobs = len(files) * len(formats)
    completed_jobs = 0
    for source in files:
        if cancelled and cancelled():
            break
        destination = output_dir
        if recursive:
            # Mirror source subfolders so equal filenames do not collide.
            destination = output_dir / source.relative_to(input_dir).parent
        results = convert_one(source, destination, formats, overwrite=overwrite)
        for result in results:
            if result.status == "converted":
                converted += 1
            elif result.status == "skipped":
                skipped += 1
            else:
                failed += 1
            completed_jobs += 1
            if on_result:
                on_result(source, result)
        if on_progress:
            on_progress(completed_jobs, total_jobs)
    return converted, skipped, failed


def _result_line(source: Path, result: FormatResult) -> str:
    label = result.format.upper()
    if result.status == "converted":
        return f"OK [{label}]: {source.name} -> {result.target.name}"
    if result.status == "skipped":
        return f"SKIPPED [{label}]: {source.name} ({result.message})"
    return f"FAILED [{label}]: {source.name}: {result.message}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Convert folders of original AO3 HTML downloads to EPUB, AZW3, MOBI or PDF."
    )
    parser.add_argument("--input", type=Path, help="folder containing AO3 HTML downloads")
    parser.add_argument("--output", type=Path, help="destination folder")
    parser.add_argument(
        "--formats",
        default="epub",
        help="comma-separated formats: epub,azw3,mobi,pdf (default: epub)",
    )
    parser.add_argument("--recursive", action="store_true", help="include subfolders")
    parser.add_argument("--overwrite", action="store_true", help="replace existing outputs")
    parser.add_argument("--version", action="version", version=f"{APP_NAME} — {APP_VERSION}")
    return parser


def cli_main(args: argparse.Namespace) -> int:
    if not args.input or not args.output:
        raise SystemExit("--input and --output must be used together")
    if not args.input.is_dir():
        raise SystemExit(f"Input folder does not exist: {args.input}")
    formats = normalize_formats(args.formats.split(","))
    files = find_html_files(args.input, args.recursive)
    if not files:
        print("No HTML files were found.", file=sys.stderr)
        return 2

    def report(source, result):
        print(_result_line(source, result))

    converted, skipped, failed = run_batch(
        args.input,
        args.output,
        formats,
        overwrite=args.overwrite,
        recursive=args.recursive,
        on_result=report,
    )
    print(f"Finished: {converted} converted, {skipped} skipped, {failed} failed")
    return 1 if failed else 0


# Tkinter is imported only for GUI use, keeping command-line and test imports light.
def gui_main() -> int:
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    class App:
        RED = "#900000"
        DARK_RED = "#6f0000"
        CREAM = "#f7f3ef"
        PALE = "#eee8e2"
        GREY = "#555555"

        def __init__(self, root):
            self.root = root
            root.title(f"{APP_NAME} — {APP_VERSION}")
            root.geometry("780x650")
            root.minsize(690, 560)
            root.configure(background=self.CREAM)
            self.events = queue.Queue()
            self.cancel = threading.Event()
            self.busy = False
            self.input_dir = tk.StringVar()
            self.output_dir = tk.StringVar()
            self.overwrite = tk.BooleanVar(value=False)
            self.recursive = tk.BooleanVar(value=False)
            self.format_vars = {
                "epub": tk.BooleanVar(value=True),
                "azw3": tk.BooleanVar(value=False),
                "mobi": tk.BooleanVar(value=False),
                "pdf": tk.BooleanVar(value=False),
            }
            self._configure_styles(ttk)
            self._build(ttk, tk, filedialog, messagebox)
            root.protocol("WM_DELETE_WINDOW", self.close)
            root.after(100, self.poll)

        def _configure_styles(self, ttk):
            style = ttk.Style(self.root)
            if "clam" in style.theme_names():
                style.theme_use("clam")
            style.configure("App.TFrame", background=self.CREAM)
            style.configure("Card.TFrame", background=self.PALE, relief="flat")
            style.configure("App.TLabel", background=self.CREAM, foreground="#222222")
            style.configure("Card.TLabel", background=self.PALE, foreground="#222222")
            style.configure("Title.TLabel", background=self.CREAM, foreground=self.RED, font=("Segoe UI", 19, "bold"))
            style.configure("Subtitle.TLabel", background=self.CREAM, foreground=self.GREY)
            style.configure("TCheckbutton", background=self.CREAM)
            style.map("TCheckbutton", background=[("active", self.CREAM)])
            style.configure("Primary.TButton", background=self.RED, foreground="white", padding=(13, 8), font=("Segoe UI", 10, "bold"))
            style.map("Primary.TButton", background=[("active", self.DARK_RED), ("disabled", "#aaaaaa")])
            style.configure("Horizontal.TProgressbar", background=self.RED, troughcolor="#d8d2cc")

        def _build(self, ttk, tk, filedialog, messagebox):
            self.filedialog = filedialog
            self.messagebox = messagebox
            main = ttk.Frame(self.root, padding=18, style="App.TFrame")
            main.pack(fill="both", expand=True)
            ttk.Label(main, text=APP_NAME, style="Title.TLabel").pack(anchor="w")
            ttk.Label(
                main,
                text="Offline batch conversion for original Archive of Our Own HTML downloads",
                style="Subtitle.TLabel",
            ).pack(anchor="w", pady=(0, 14))

            card = ttk.Frame(main, padding=14, style="Card.TFrame")
            card.pack(fill="x")
            self._folder_row(card, ttk, "AO3 HTML folder", self.input_dir, self.pick_input)
            self._folder_row(card, ttk, "Destination folder", self.output_dir, self.pick_output)

            ttk.Label(main, text="Output formats", style="App.TLabel", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(14, 4))
            formats = ttk.Frame(main, style="App.TFrame")
            formats.pack(fill="x")
            labels = {"epub": "EPUB", "azw3": "AZW3 (Kindle)", "mobi": "MOBI (legacy Kindle)", "pdf": "PDF"}
            for fmt in SUPPORTED_FORMATS:
                ttk.Checkbutton(formats, text=labels[fmt], variable=self.format_vars[fmt]).pack(side="left", padx=(0, 18))

            options = ttk.Frame(main, style="App.TFrame")
            options.pack(fill="x", pady=(11, 0))
            ttk.Checkbutton(options, text="Include subfolders", variable=self.recursive).pack(side="left", padx=(0, 20))
            ttk.Checkbutton(options, text="Overwrite existing files", variable=self.overwrite).pack(side="left")

            if not optional_engine_available():
                ttk.Label(
                    main,
                    text="Source mode: install project requirements to enable AZW3, MOBI and PDF. They are included in the Windows build.",
                    style="Subtitle.TLabel",
                    wraplength=720,
                ).pack(anchor="w", pady=(8, 0))

            controls = ttk.Frame(main, style="App.TFrame")
            controls.pack(fill="x", pady=(14, 10))
            self.start_button = ttk.Button(controls, text="Convert files", style="Primary.TButton", command=self.start_job)
            self.start_button.pack(side="left")
            self.cancel_button = ttk.Button(controls, text="Cancel after current file", command=self.cancel.set, state="disabled")
            self.cancel_button.pack(side="left", padx=9)
            self.open_button = ttk.Button(controls, text="Open destination", command=self.open_destination)
            self.open_button.pack(side="right")

            self.progress = ttk.Progressbar(main, mode="determinate")
            self.progress.pack(fill="x")
            self.status = ttk.Label(main, text="Choose folders and at least one output format.", style="App.TLabel")
            self.status.pack(anchor="w", pady=(5, 8))
            self.log = tk.Text(main, height=15, wrap="word", state="disabled", background="white", foreground="#222222", relief="solid", borderwidth=1)
            self.log.pack(fill="both", expand=True)

        def _folder_row(self, parent, ttk, label, variable, command):
            ttk.Label(parent, text=label, style="Card.TLabel", font=("Segoe UI", 9, "bold")).pack(anchor="w")
            row = ttk.Frame(parent, style="Card.TFrame")
            row.pack(fill="x", pady=(2, 10))
            ttk.Entry(row, textvariable=variable).pack(side="left", fill="x", expand=True)
            ttk.Button(row, text="Browse…", command=command).pack(side="left", padx=(8, 0))

        def pick_input(self):
            value = self.filedialog.askdirectory(title="Select the folder containing AO3 HTML files")
            if value:
                self.input_dir.set(value)

        def pick_output(self):
            value = self.filedialog.askdirectory(title="Select the destination folder")
            if value:
                self.output_dir.set(value)

        def selected_formats(self):
            return tuple(fmt for fmt in SUPPORTED_FORMATS if self.format_vars[fmt].get())

        def start_job(self):
            source = Path(self.input_dir.get())
            output = Path(self.output_dir.get()) if self.output_dir.get() else None
            formats = self.selected_formats()
            if not source.is_dir() or output is None:
                self.messagebox.showerror("Folders required", "Choose an existing AO3 HTML folder and a destination folder.")
                return
            if source.resolve() == output.resolve():
                self.messagebox.showerror("Different folders required", "Choose a separate destination folder.")
                return
            if not formats:
                self.messagebox.showerror("Format required", "Select at least one output format.")
                return
            files = find_html_files(source, self.recursive.get())
            if not files:
                self.messagebox.showinfo("No files found", "No .html or .htm files were found in that folder.")
                return
            if any(fmt != "epub" for fmt in formats) and not optional_engine_available():
                self.messagebox.showerror(
                    "Optional-format engine missing",
                    "AZW3, MOBI and PDF require the installed project requirements. "
                    "Use the packaged Windows build or install requirements.txt.",
                )
                return
            self.busy = True
            self.cancel.clear()
            self.start_button.config(state="disabled")
            self.cancel_button.config(state="normal")
            self.progress.config(maximum=len(files) * len(formats), value=0)
            self.status.config(text=f"Preparing {len(files)} file(s)…")
            threading.Thread(
                target=self.worker,
                args=(source, output, formats, self.overwrite.get(), self.recursive.get()),
                daemon=True,
            ).start()

        def worker(self, source, output, formats, overwrite, recursive):
            def result_callback(html_file, result):
                self.events.put(("result", _result_line(html_file, result)))

            def progress_callback(done, total):
                self.events.put(("progress", done, total))

            try:
                counts = run_batch(
                    source,
                    output,
                    formats,
                    overwrite=overwrite,
                    recursive=recursive,
                    on_result=result_callback,
                    on_progress=progress_callback,
                    cancelled=self.cancel.is_set,
                )
                self.events.put(("done", *counts, self.cancel.is_set()))
            except Exception as exc:
                self.events.put(("fatal", str(exc) or exc.__class__.__name__))

        def poll(self):
            try:
                while True:
                    event = self.events.get_nowait()
                    if event[0] == "result":
                        self.append_log(event[1])
                    elif event[0] == "progress":
                        self.progress["value"] = event[1]
                        self.status.config(text=f"Completed {event[1]} of {event[2]} format jobs")
                    elif event[0] == "done":
                        self.finish(f"Finished: {event[1]} converted, {event[2]} skipped, {event[3]} failed" + (" (cancelled)" if event[4] else ""))
                    elif event[0] == "fatal":
                        self.finish(f"Stopped: {event[1]}")
                        self.messagebox.showerror("Conversion stopped", event[1])
            except queue.Empty:
                pass
            self.root.after(100, self.poll)

        def append_log(self, line):
            self.log.config(state="normal")
            self.log.insert("end", line + "\n")
            self.log.see("end")
            self.log.config(state="disabled")

        def finish(self, message):
            self.busy = False
            self.start_button.config(state="normal")
            self.cancel_button.config(state="disabled")
            self.status.config(text=message)

        def open_destination(self):
            import os
            import subprocess

            path = Path(self.output_dir.get()) if self.output_dir.get() else None
            if not path or not path.is_dir():
                self.messagebox.showinfo("Destination unavailable", "Choose or create a destination folder first.")
                return
            if sys.platform.startswith("win"):
                os.startfile(path)  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(path)])
            else:
                subprocess.Popen(["xdg-open", str(path)])

        def close(self):
            if self.busy and not self.messagebox.askyesno("Conversion in progress", "Stop after the current file and close?"):
                return
            self.cancel.set()
            self.root.destroy()

    root = tk.Tk()
    App(root)
    root.mainloop()
    return 0


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.input or args.output:
        return cli_main(args)
    return gui_main()


if __name__ == "__main__":
    raise SystemExit(main())
