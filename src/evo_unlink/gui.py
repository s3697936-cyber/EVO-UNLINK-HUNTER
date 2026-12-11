"""Small cross-platform Tkinter desktop front-end for safe local workflows."""
import json
import subprocess
from pathlib import Path
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .scope import load_scope
from .testplan import build_test_plan
from .unlink_workflow import build_unlink_plan


class Workbench:
    def __init__(self, root):
        self.root = root
        root.title("EVØ UNLINK HUNTER — Assessment Workbench")
        root.geometry("820x620")
        root.minsize(680, 480)
        self.scope_path = tk.StringVar()
        self.provider_selection = tk.StringVar(value="multiple")
        self.status = tk.StringVar(value="Ready — local, read-only assessment tools")
        self._busy = False
        self._action_buttons = []
        self._build()

    def _build(self):
        outer = ttk.Frame(self.root, padding=16)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="EVØ UNLINK HUNTER", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        ttk.Label(outer, text="Authorized Android account-link assessment workbench").pack(
            anchor="w", pady=(0, 12)
        )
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
            ("Generate comprehensive 12-domain plan", self._security_plan),
            ("Run offline CP integrity lab", self._cp_lab),
            ("Run offline unlink lifecycle lab", self._unlink_lab),
            ("Analyze APK end-to-end (read-only)", self._analyze_apk),
            ("Check provider capabilities", self._capabilities),
            ("Run unlink preflight (no action)", self._preflight),
        ]
        for label, callback in buttons:
            button = ttk.Button(actions, text=label, command=callback)
            button.pack(fill="x", pady=3)
            self._action_buttons.append(button)
        provider_frame = ttk.LabelFrame(outer, text="Provider-aware unlink work order (manual only)", padding=10)
        provider_frame.pack(fill="x", pady=6)
        ttk.Label(provider_frame, text="Provider").pack(side="left")
        ttk.Combobox(
            provider_frame,
            textvariable=self.provider_selection,
            state="readonly",
            values=("multiple", "activision", "facebook", "google", "apple", "game_center", "codm_game_link"),
            width=22,
        ).pack(side="left", padx=8)
        work_order_button = ttk.Button(
            provider_frame,
            text="Generate work order",
            command=self._unlink_plan,
        )
        work_order_button.pack(side="left")
        self._action_buttons.append(work_order_button)
        ttk.Label(outer, text="Output", font=("Segoe UI", 10, "bold")).pack(
            anchor="w", pady=(12, 4)
        )
        self.output = tk.Text(outer, height=15, wrap="word", state="disabled")
        self.output.pack(fill="both", expand=True)
        ttk.Label(outer, textvariable=self.status).pack(anchor="w", pady=(8, 0))
        ttk.Label(
            outer,
            text=(
                "This interface does not log in, modify accounts, bypass authentication, "
                "or perform unlink operations."
            ),
            wraplength=760,
        ).pack(anchor="w", pady=(4, 0))

    def _set_busy(self, busy):
        self._busy = busy
        state = "disabled" if busy else "normal"
        for button in self._action_buttons:
            button.configure(state=state)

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
        if self._busy:
            return
        self._set_busy(True)
        self.status.set("Starting: " + " ".join(args))

        def worker():
            try:
                result = subprocess.run(
                    [sys.executable, "-m", "evo_unlink.cli", *args],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=120,
                    check=False,
                )
                rendered = result.stdout
                if result.stderr:
                    rendered += "\n" + result.stderr
                rendered = rendered or "(No output)"
                self.root.after(0, self._append, rendered)
                self.root.after(
                    0, self.status.set, f"Finished with exit code {result.returncode}"
                )
            except subprocess.TimeoutExpired:
                self.root.after(0, self._append, "Error: command exceeded the 120-second timeout.")
                self.root.after(0, self.status.set, "Command timed out")
            except OSError as exc:
                self.root.after(0, self._append, f"Could not start command: {exc}")
                self.root.after(0, self.status.set, "Command failed")
            finally:
                self.root.after(0, self._set_busy, False)

        threading.Thread(target=worker, daemon=True).start()

    def _selected_scope(self):
        path = self.scope_path.get().strip()
        if not path:
            messagebox.showinfo("Scope required", "Choose your private scope.json first.")
            return None
        try:
            return load_scope(path)
        except (OSError, ValueError) as exc:
            messagebox.showerror("Invalid scope", str(exc))
            return None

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

    def _capabilities(self):
        self._run(["capabilities", "--provider", self.provider_selection.get()])

    def _preflight(self):
        path = self.scope_path.get().strip()
        if not path:
            messagebox.showinfo("Scope required", "Choose your private scope.json first.")
            return
        self._run(["preflight", "--scope", path, "--provider", self.provider_selection.get()])

    def _unlink_plan(self):
        data = self._selected_scope()
        if data is None:
            return
        try:
            plan = build_unlink_plan(data, self.provider_selection.get())
        except ValueError as exc:
            messagebox.showerror("Could not create work order", str(exc))
            return
        target = filedialog.asksaveasfilename(
            title="Save provider-aware manual unlink work order",
            defaultextension=".json",
            initialfile="evo-unlink-work-order.json",
            filetypes=[("JSON files", "*.json")],
        )
        if not target:
            return
        try:
            with open(target, "w", encoding="utf-8", newline="\n") as output:
                json.dump(plan, output, ensure_ascii=False, indent=2)
                output.write("\n")
            self._append(
                f"Created provider work order: {target}\n"
                f"Providers: {len(plan['provider_work_orders'])}\n"
                "Manual operator handoff only; no account or network actions performed."
            )
            self.status.set("Provider work order saved")
        except OSError as exc:
            messagebox.showerror("Could not save work order", str(exc))

    def _security_plan(self):
        path = self.scope_path.get().strip()
        if not path:
            messagebox.showinfo("Scope required", "Choose your private scope.json first.")
            return
        self._run(["security-plan", "--scope", path, "--out", "evidence/security-plan.json"])

    def _cp_lab(self):
        self._run(["cp-lab"])

    def _unlink_lab(self):
        self._run(["unlink-lab"])

    def _analyze_apk(self):
        apk_path = filedialog.askopenfilename(
            title="Select CODM Global APK or test APK",
            filetypes=[("Android APK", "*.apk"), ("All files", "*.*")],
        )
        if not apk_path:
            return
        parent = filedialog.askdirectory(title="Choose a parent folder for the assessment output")
        if not parent:
            return
        output_dir = Path(parent) / (Path(apk_path).stem + "_evo_assessment")
        report_path = output_dir / "assessment.json"
        self._run([
            "analyze-apk", apk_path,
            "--out-dir", str(output_dir),
            "--out", str(report_path),
        ])

    def _plan(self):
        data = self._selected_scope()
        if data is None:
            return
        plan = build_test_plan(data["case_id"], [item["alias"] for item in data["accounts"]])
        target = filedialog.asksaveasfilename(
            title="Save test plan",
            defaultextension=".json",
            initialfile="evo-unlink-test-plan.json",
            filetypes=[("JSON files", "*.json")],
        )
        if not target:
            return
        try:
            with open(target, "w", encoding="utf-8", newline="\n") as output:
                json.dump(plan, output, ensure_ascii=False, indent=2)
                output.write("\n")
            self._append(
                f"Created manual test plan: {target}\n"
                "14 cases; no network or account actions performed."
            )
            self.status.set("Test plan saved")
        except OSError as exc:
            messagebox.showerror("Could not save plan", str(exc))


def main():
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        raise RuntimeError(
            "The desktop interface needs a graphical display and Tk support. "
            "Install python3-tk on Debian/Kali/Ubuntu, or use the CLI."
        ) from exc
    Workbench(root)
    root.mainloop()
