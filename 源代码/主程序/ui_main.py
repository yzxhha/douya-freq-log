"""豆芽守听日志的 tkinter 界面。"""

import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk
from typing import Any, Dict, List, Optional

from exporter import export_html, export_json
from stats import heatmap, summarize
from storage import JsonLogStorage, StorageError, validate_entry


class LogDialog(tk.Toplevel):
    """新增或编辑守听记录。"""

    def __init__(self, parent: tk.Misc, entry: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(parent)
        self.result = None
        self.entry = entry
        self.title("编辑守听记录" if entry else "新增守听记录")
        self.transient(parent)
        self.resizable(True, False)
        self.grab_set()
        self.vars = {
            "frequency_mhz": tk.StringVar(value=str(entry["frequency_mhz"]) if entry else ""),
            "timestamp": tk.StringVar(
                value=entry["timestamp"][:16].replace("T", " ") if entry else datetime.now().strftime("%Y-%m-%d %H:%M")
            ),
            "signal_strength": tk.StringVar(value=str(entry["signal_strength"]) if entry else "3"),
            "callsign": tk.StringVar(value=entry["callsign"] if entry else ""),
            "location": tk.StringVar(value=entry["location"] if entry else ""),
            "mode": tk.StringVar(value=entry["mode"] if entry else "FM"),
        }
        self._build()

    def _build(self) -> None:
        frame = ttk.Frame(self, padding=18)
        frame.grid(sticky="nsew")
        self.columnconfigure(0, weight=1)
        fields = [
            ("频率 (MHz) *", "frequency_mhz"),
            ("日期时间 *", "timestamp"),
            ("信号强度 *", "signal_strength"),
            ("呼号 / 听到的台站", "callsign"),
            ("位置（可选）", "location"),
            ("模式", "mode"),
        ]
        for row, (label, key) in enumerate(fields):
            ttk.Label(frame, text=label).grid(row=row, column=0, sticky="w", padx=(0, 12), pady=6)
            if key == "signal_strength":
                widget = ttk.Combobox(frame, textvariable=self.vars[key], values=("1", "2", "3", "4", "5"), state="readonly", width=28)
            elif key == "mode":
                widget = ttk.Combobox(frame, textvariable=self.vars[key], values=("FM", "AM"), state="readonly", width=28)
            else:
                widget = ttk.Entry(frame, textvariable=self.vars[key], width=32)
            widget.grid(row=row, column=1, sticky="ew", pady=6)
        ttk.Label(frame, text="备注").grid(row=6, column=0, sticky="nw", padx=(0, 12), pady=6)
        self.notes = tk.Text(frame, width=34, height=4, wrap="word")
        self.notes.grid(row=6, column=1, sticky="ew", pady=6)
        if self.entry:
            self.notes.insert("1.0", self.entry["notes"])
        buttons = ttk.Frame(frame)
        buttons.grid(row=7, column=0, columnspan=2, sticky="e", pady=(12, 0))
        ttk.Button(buttons, text="取消", command=self.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(buttons, text="保存记录", command=self._save).pack(side="right")
        frame.columnconfigure(1, weight=1)
        self.bind("<Escape>", lambda _event: self.destroy())
        self.bind("<Control-Return>", lambda _event: self._save())
        self.update_idletasks()
        self.geometry("+{}+{}".format(self.master.winfo_rootx() + 80, self.master.winfo_rooty() + 60))

    def _save(self) -> None:
        try:
            frequency = float(self.vars["frequency_mhz"].get().strip())
            raw_time = self.vars["timestamp"].get().strip()
            parsed_time = datetime.fromisoformat(raw_time.replace(" ", "T"))
            strength = int(self.vars["signal_strength"].get())
            record = {
                "id": self.entry["id"] if self.entry else JsonLogStorage.new_entry_id(),
                "frequency_mhz": frequency,
                "timestamp": parsed_time.isoformat(timespec="seconds"),
                "signal_strength": strength,
                "callsign": self.vars["callsign"].get(),
                "notes": self.notes.get("1.0", "end-1c"),
                "location": self.vars["location"].get(),
                "mode": self.vars["mode"].get(),
            }
            self.result = validate_entry(record)
        except (ValueError, StorageError) as error:
            messagebox.showerror("记录无效", "请检查必填字段。\n{}".format(error), parent=self)
            return
        self.destroy()


class DouyaApp:
    """管理记录、筛选、统计以及文件操作。"""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.storage = JsonLogStorage()
        self.entries = self.storage.load()
        self.sort_field = "timestamp"
        self.sort_reverse = True
        self.frequency_filter = tk.StringVar()
        self.station_filter = tk.StringVar()
        self.start_filter = tk.StringVar()
        self.end_filter = tk.StringVar()
        self._configure()
        self._build()
        self.refresh()

    def _configure(self) -> None:
        self.root.title("豆芽守听日志 · Douya Frequency Log")
        self.root.geometry("1120x760")
        self.root.minsize(850, 580)
        style = ttk.Style(self.root)
        try:
            style.theme_use("vista")
        except tk.TclError:
            style.theme_use("clam")
        style.configure("Title.TLabel", font=("Microsoft YaHei UI", 19, "bold"), foreground="#173f91")
        style.configure("Subtitle.TLabel", foreground="#5c6e86")
        style.configure("Treeview", rowheight=29)
        style.configure("Treeview.Heading", font=("Microsoft YaHei UI", 9, "bold"))

    def _build(self) -> None:
        outer = ttk.Frame(self.root, padding=18)
        outer.pack(fill="both", expand=True)
        header = ttk.Frame(outer)
        header.pack(fill="x")
        title_box = ttk.Frame(header)
        title_box.pack(side="left", fill="x", expand=True)
        ttk.Label(title_box, text="📻 豆芽守听日志", style="Title.TLabel").pack(anchor="w")
        ttk.Label(title_box, text="把每一次守听发现，变成清晰可回顾的无线电记录", style="Subtitle.TLabel").pack(anchor="w", pady=(3, 0))
        ttk.Button(header, text="＋ 新增记录", command=self.add_entry).pack(side="right", padx=(8, 0), pady=8)

        toolbar = ttk.Frame(outer)
        toolbar.pack(fill="x", pady=(17, 10))
        ttk.Label(toolbar, text="频率").pack(side="left")
        frequency_entry = ttk.Entry(toolbar, textvariable=self.frequency_filter, width=11)
        frequency_entry.pack(side="left", padx=(5, 10))
        ttk.Label(toolbar, text="呼号/台站").pack(side="left")
        station_entry = ttk.Entry(toolbar, textvariable=self.station_filter, width=16)
        station_entry.pack(side="left", padx=(5, 10))
        ttk.Label(toolbar, text="从").pack(side="left")
        start_entry = ttk.Entry(toolbar, textvariable=self.start_filter, width=11)
        start_entry.pack(side="left", padx=(5, 6))
        ttk.Label(toolbar, text="至").pack(side="left")
        end_entry = ttk.Entry(toolbar, textvariable=self.end_filter, width=11)
        end_entry.pack(side="left", padx=(5, 10))
        ttk.Button(toolbar, text="筛选", command=self.refresh).pack(side="left")
        ttk.Button(toolbar, text="清除", command=self.clear_filters).pack(side="left", padx=(5, 0))
        for filter_entry in (frequency_entry, station_entry, start_entry, end_entry):
            filter_entry.bind("<Return>", lambda _event: self.refresh())

        actions = ttk.Frame(outer)
        actions.pack(fill="x", pady=(0, 8))
        for label, command in (
            ("编辑所选", self.edit_entry),
            ("删除所选", self.delete_entry),
            ("导入 JSON", self.import_json),
            ("导出 JSON", self.export_json_file),
            ("导出 HTML 报告", self.export_html_file),
        ):
            ttk.Button(actions, text=label, command=command).pack(side="left", padx=(0, 7))
        self.status = ttk.Label(actions, text="", style="Subtitle.TLabel")
        self.status.pack(side="right")

        table_frame = ttk.Frame(outer)
        table_frame.pack(fill="both", expand=True)
        columns = ("timestamp", "frequency", "mode", "signal", "callsign", "location", "notes")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        labels = {
            "timestamp": ("日期时间", 145),
            "frequency": ("频率 (MHz)", 105),
            "mode": ("模式", 62),
            "signal": ("信号", 85),
            "callsign": ("呼号 / 台站", 145),
            "location": ("位置", 115),
            "notes": ("备注", 300),
        }
        for key, (label, width) in labels.items():
            self.tree.heading(key, text=label, command=lambda field=key: self.sort_by(field))
            self.tree.column(key, width=width, minwidth=55, stretch=(key == "notes"), anchor="w")
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="left", fill="y")
        self.tree.bind("<Double-1>", lambda _event: self.edit_entry())

        summary_frame = ttk.Frame(outer)
        summary_frame.pack(fill="x", pady=(13, 0))
        self.summary_label = ttk.Label(summary_frame, text="", font=("Microsoft YaHei UI", 10, "bold"))
        self.summary_label.pack(anchor="w")
        self.heat_canvas = tk.Canvas(summary_frame, height=205, background="white", highlightthickness=1, highlightbackground="#dce5ef")
        self.heat_canvas.pack(fill="x", pady=(8, 0))
        self.heat_canvas.bind("<Configure>", lambda _event: self.draw_heatmap())

    def filtered_entries(self) -> List[Dict[str, Any]]:
        frequency = self.frequency_filter.get().strip().casefold()
        station = self.station_filter.get().strip().casefold()
        start = self.start_filter.get().strip()
        end = self.end_filter.get().strip()
        for value, label in ((start, "开始日期"), (end, "结束日期")):
            if value:
                try:
                    datetime.strptime(value, "%Y-%m-%d")
                except ValueError:
                    raise ValueError("{}请使用 YYYY-MM-DD 格式。".format(label))
        if start and end and start > end:
            raise ValueError("开始日期不能晚于结束日期。")
        result = []
        for entry in self.entries:
            day = entry["timestamp"][:10]
            if frequency and frequency not in "{:.3f}".format(entry["frequency_mhz"]):
                continue
            if station and station not in entry["callsign"].casefold():
                continue
            if start and day < start:
                continue
            if end and day > end:
                continue
            result.append(entry)
        return result

    def refresh(self) -> None:
        try:
            entries = self.filtered_entries()
        except ValueError as error:
            messagebox.showerror("筛选条件无效", str(error), parent=self.root)
            return
        self.tree.delete(*self.tree.get_children())
        entries.sort(key=lambda item: item[self.sort_field], reverse=self.sort_reverse)
        for entry in entries:
            self.tree.insert(
                "",
                "end",
                iid=entry["id"],
                values=(
                    entry["timestamp"].replace("T", " ")[:19],
                    "{:.3f}".format(entry["frequency_mhz"]),
                    entry["mode"],
                    "▮" * entry["signal_strength"] + "▯" * (5 - entry["signal_strength"]),
                    entry["callsign"],
                    entry["location"],
                    entry["notes"],
                ),
            )
        self.status.configure(text="显示 {} / {} 条".format(len(entries), len(self.entries)))
        summary = summarize(entries)
        active = summary["most_active_frequency"]
        self.summary_label.configure(
            text="总日志：{} 条     最活跃频率：{}".format(summary["total_logs"], active + " MHz" if active else "暂无")
        )
        self.draw_heatmap()

    def draw_heatmap(self) -> None:
        canvas = self.heat_canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), 420)
        height = max(canvas.winfo_height(), 140)
        data = heatmap(self.entries)
        frequencies, days = data["frequencies"], data["days"]
        canvas.create_text(14, 14, anchor="nw", text="信号强度热图  ·  频率 × 日期（格内为平均信号强度）", fill="#173f91", font=("Microsoft YaHei UI", 10, "bold"))
        if not frequencies or not days:
            canvas.create_text(width / 2, 80, text="添加几条守听记录后，这里就会呈现你的频率与信号轨迹。", fill="#607089")
            return
        left, top = 105, 42
        cell_width = max(28, (width - left - 12) / len(days))
        cell_height = min(23, (height - top - 8) / len(frequencies))
        for column, day in enumerate(days):
            x = left + column * cell_width + cell_width / 2
            canvas.create_text(x, top - 8, text=day[5:], fill="#607089", font=("Segoe UI", 8))
        for row, frequency in enumerate(frequencies):
            y = top + row * cell_height
            canvas.create_text(left - 9, y + cell_height / 2, text=frequency, anchor="e", fill="#34445a", font=("Segoe UI", 9))
            for column, day in enumerate(days):
                value = data["cells"].get(frequency + "|" + day, 0)
                shade = int(244 - value * 32)
                color = "#edf1f6" if not value else "#{:02x}{:02x}e8".format(max(34, shade), max(78, shade + 10))
                x1 = left + column * cell_width
                canvas.create_rectangle(x1 + 2, y + 1, x1 + cell_width - 2, y + cell_height - 1, fill=color, outline="")
                if value:
                    canvas.create_text(x1 + cell_width / 2, y + cell_height / 2, text="{:.1f}".format(value), fill="white", font=("Segoe UI", 8, "bold"))
        canvas.create_text(left, height - 12, anchor="w", text="弱  1", fill="#607089", font=("Segoe UI", 8))
        canvas.create_text(left + 115, height - 12, anchor="w", text="强  5", fill="#607089", font=("Segoe UI", 8))

    def clear_filters(self) -> None:
        for variable in (self.frequency_filter, self.station_filter, self.start_filter, self.end_filter):
            variable.set("")
        self.refresh()

    def sort_by(self, field: str) -> None:
        if field not in ("timestamp", "signal"):
            return
        data_field = "signal_strength" if field == "signal" else field
        if self.sort_field == data_field:
            self.sort_reverse = not self.sort_reverse
        else:
            self.sort_field = data_field
            self.sort_reverse = True
        self.refresh()

    def selected_entry(self) -> Optional[Dict[str, Any]]:
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("请选择记录", "请先在列表中选择一条记录。", parent=self.root)
            return None
        identifier = selection[0]
        return next((entry for entry in self.entries if entry["id"] == identifier), None)

    def add_entry(self) -> None:
        dialog = LogDialog(self.root)
        self.root.wait_window(dialog)
        if dialog.result:
            self.entries.append(dialog.result)
            self.persist()

    def edit_entry(self) -> None:
        entry = self.selected_entry()
        if entry is None:
            return
        dialog = LogDialog(self.root, entry)
        self.root.wait_window(dialog)
        if dialog.result:
            self.entries = [dialog.result if item["id"] == entry["id"] else item for item in self.entries]
            self.persist()

    def delete_entry(self) -> None:
        entry = self.selected_entry()
        if entry is None:
            return
        if messagebox.askyesno("确认删除", "确定删除 {} MHz 的这条守听记录吗？".format(entry["frequency_mhz"]), parent=self.root):
            self.entries = [item for item in self.entries if item["id"] != entry["id"]]
            self.persist()

    def persist(self) -> None:
        try:
            self.storage.save(self.entries)
        except StorageError as error:
            messagebox.showerror("保存失败", str(error), parent=self.root)
            try:
                self.entries = self.storage.load()
            except StorageError:
                pass
        self.refresh()

    def import_json(self) -> None:
        path = filedialog.askopenfilename(
            parent=self.root, title="选择豆芽守听日志 JSON", filetypes=(("JSON 文件", "*.json"), ("所有文件", "*.*"))
        )
        if not path:
            return
        try:
            imported = JsonLogStorage.read_import_file(path)
        except StorageError as error:
            messagebox.showerror("导入失败", str(error), parent=self.root)
            return
        existing_ids = {entry["id"] for entry in self.entries}
        additions = [entry for entry in imported if entry["id"] not in existing_ids]
        if not additions:
            messagebox.showinfo("无需导入", "文件中的记录已全部存在，没有重复添加。", parent=self.root)
            return
        if not messagebox.askyesno(
            "确认导入", "校验通过，将新增 {} 条记录；相同记录编号会跳过。是否继续？".format(len(additions)), parent=self.root
        ):
            return
        self.entries.extend(additions)
        self.persist()
        messagebox.showinfo("导入完成", "已导入 {} 条记录。".format(len(additions)), parent=self.root)

    def export_json_file(self) -> None:
        path = filedialog.asksaveasfilename(
            parent=self.root, title="导出 JSON 备份", defaultextension=".json", initialfile="douya-freq-log.json",
            filetypes=(("JSON 文件", "*.json"),),
        )
        if not path:
            return
        try:
            export_json(self.entries, path)
        except (OSError, StorageError) as error:
            messagebox.showerror("导出失败", str(error), parent=self.root)
            return
        messagebox.showinfo("导出完成", "JSON 备份已保存。", parent=self.root)

    def export_html_file(self) -> None:
        path = filedialog.asksaveasfilename(
            parent=self.root, title="导出离线 HTML 报告", defaultextension=".html", initialfile="douya-freq-log-report.html",
            filetypes=(("HTML 文件", "*.html"),),
        )
        if not path:
            return
        try:
            export_html(self.entries, path)
        except (OSError, StorageError) as error:
            messagebox.showerror("导出失败", str(error), parent=self.root)
            return
        messagebox.showinfo("导出完成", "自包含 HTML 报告已保存，可离线打开。", parent=self.root)


def main() -> None:
    root = tk.Tk()
    try:
        DouyaApp(root)
    except StorageError as error:
        messagebox.showerror("日志读取失败", str(error), parent=root)
        root.destroy()
        return
    root.mainloop()
