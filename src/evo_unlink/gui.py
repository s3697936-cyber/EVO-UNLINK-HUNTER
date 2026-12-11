"""Small cross-platform Tkinter desktop front-end for safe local workflows."""
import json
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk


class Workbench:
    def __init__(self, root):
        self.root = root
        root.title("EVØ UNLINK HUNTER — Assessment Workbench")
        root.geometry("820x620")
        root.minsize(680, 480)
        self.scope_path = tk.StringVar()
        self.status = tk.StringVar(value="Ready — local, read-only assessment tools")
        self._build()

    def _build(self):
        outer = ttk.Frame(self.root, padding=16)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="EVØ UNLINK HUNTER", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        ttk.Label(outer, text="Authorized Android account-link assessment workbench").pack(anchor="w", pady=(0, 12))
        scope = ttk.LabelFrame(outer, text="Private test scope", padding=10)
        scope.pack(fill="x", pady=6)
        line = ttk.Frame(scope)
        line.pack(fill="x")
        ttk.Entry(line, textvariable=self.scope_path).pack(side="left", fill="x", expand=True)
        ttk.Button(line, text="Browse…", command=self._browse).pack(side="left", padx=(8, 0))
        actions = ttk.LabelFrame(outer, text="Local workflows", padding=10)
        actions.pack(fill="x", pady=6)
        buttons = [
            ("Run diagnostics", self._doctor),
            ("Validate scope", self._validate),
            ("List Android devices (read-only)", self._adb),
            ("Generate 14-case test plan", self._plan),
        ]
        for label, callback in buttons:
            ttk.Button(actions, text=label, command=callback).pack(fill="x", pady=3)
        ttk.Label(outer, text="Output", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(12, 4))
        self.output = tk.Text(outer, height=15, wrap="word", state="disabled")
        self.output.pack(fill="both", expand=True)
        ttk.Label(outer, textvariable=self.status).pack(anchor="w", pady=(8, 0))
        ttk.Label(
            outer,
            text="This interface does not log in, modify accounts, bypass authentication, or perform unlink operations.",
            wraplength=760,
        ).pack(anchor="w", pady=(4, 0))

    def _browse(self):
        path = filedialog.askopenfilename(
            title="Select private scope JSON",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
        )
        if path:
            self.scope_path.set(path)

    def _append(self, value):
        self.output.configure(state="normal")
        self.output.insert("end", value + "\n\n")
        self.output.see("end")
        self.output.configure(state="disabled")

    def _run(self, args):
        def worker():
            self.root.after(0, self.status.set, "Running: " + " ".join(args))
            try:
                result = subprocess.run(
                    [sys.executable, "-m", "evo_unlink.cli", *args],
                    capture_output=True, text=True, timeout=120, check=False,
                )
                rendered = result.stdout
                if result.stderr:
                    rendered += "\n" + result.stderr
                rendered = rendered or "(No output)"
                self.root.after(0, self._append, rendered)
                self.root.after(0, self.status.set, f"Finished with exit code {result.returncode}")
            except (OSError, subprocess.TimeoutExpired) as exc:
                self.root.after(0, self._append, f"Error: {exc}")
                self.root.after(0, self.status.set, "Command failed")
        threading.Thread(target=worker, daemon=True).start()

    def _doctor(self):
        self._run(["doctor"])

    def _validate(self):
        path = self.scope_path.get().strip()
        if not path:
            messagebox.showinfo("Scope required", "Choose your private scope.json first.")
            return
        self._run(["validate-scope", path])

    def _adb(self):
        self._run(["adb-devices", "--package", "com.activision.callofduty.shooter"])

    def _plan(self):
        path = self.scope_path.get().strip()
        if not path:
            messagebox.showinfo("Scope required", "Choose your private scope.json first.")
            return
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            from .testplan import build_test_plan
            aliases = [item["alias"] for item in data.get("accounts", [])]
            plan = build_test_plan(data.get("case_id"), aliases)
            target = filedialog.asksaveasfilename(
                title="Save test plan", defaultextension=".json",
                initialfile="evo-unlink-test-plan.json",
                filetypes=[("JSON files", "*.json")],
            )
            if target:
                Path(target).write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                self._append(f"Created manual test plan: {target}\n14 cases; no network or account actions performed.")
        except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
            messagebox.showerror("Could not generate plan", str(exc))


def main():
    root = tk.Tk()
    Workbench(root)
    root.mainloop()
