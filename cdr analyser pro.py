import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import matplotlib.pyplot as plt
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
import os

class ModernCDRViewer:
    def __init__(self, root):
        self.root = root
        self.root.title("CDR Analyzer Pro")
        self.root.geometry("1200x700")
        self.root.configure(bg="black")

        self.data = None
        self.filtered = None

        self.build_ui()

    def build_ui(self):
        header = tk.Label(self.root, text="📊 CDR Analyzer Dashboard",
                          font=("Segoe UI", 18, "bold"),
                          bg="black", fg="white")
        header.pack(fill=tk.X)

        toolbar = tk.Frame(self.root, bg="black")
        toolbar.pack(fill=tk.X, pady=5)

        self.btn(toolbar, "Browse", self.open_file)
        self.btn(toolbar, "Duration", self.duration_chart)
        self.btn(toolbar, "Bar", self.call_type_chart)
        self.btn(toolbar, "Pie", self.call_type_pie)
        self.btn(toolbar, "Top 5", self.top5_contacts)
        self.btn(toolbar, "Timeline", self.timeline_graph)
        self.btn(toolbar, "Map", self.plot_map)
        self.btn(toolbar, "Export Report", self.export_report)

        self.search_box = tk.Entry(toolbar, width=25,
                                  bg="black", fg="white",
                                  insertbackground="white")
        self.search_box.pack(side=tk.LEFT, padx=10)

        self.btn(toolbar, "Search", self.search)
        self.btn(toolbar, "Reset", self.reset)

        style = ttk.Style()
        style.theme_use("clam")

        style.configure("Treeview",
                        background="black",
                        foreground="white",
                        fieldbackground="black")

        style.configure("Treeview.Heading",
                        background="black",
                        foreground="white")

        self.tree = ttk.Treeview(self.root)
        self.tree.pack(fill=tk.BOTH, expand=True)

    def btn(self, parent, text, cmd):
        tk.Button(parent, text=text, command=cmd,
                  bg="black", fg="white",
                  relief="flat").pack(side=tk.LEFT, padx=4)

    # -------- FILE LOAD --------
    def open_file(self):
        path = filedialog.askopenfilename(filetypes=[("CSV", "*.csv")])
        if not path:
            return
        self.data = pd.read_csv(path)
        self.data.columns = self.data.columns.str.lower()
        self.filtered = self.data.copy()
        self.populate(self.filtered)

    def populate(self, df):
        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = list(df.columns)
        self.tree["show"] = "headings"

        for col in df.columns:
            self.tree.heading(col, text=col.upper())

        for _, row in df.iterrows():
            self.tree.insert("", "end", values=list(row))

    def search(self):
        key = self.search_box.get().lower()
        self.filtered = self.data[self.data.apply(
            lambda r: r.astype(str).str.lower().str.contains(key).any(), axis=1)]
        self.populate(self.filtered)

    def reset(self):
        self.filtered = self.data.copy()
        self.populate(self.filtered)

    # -------- GRAPHS --------
    def duration_chart(self, show=True):
        df = self.filtered.copy()
        df["duration"] = pd.to_numeric(df["duration"].astype(str).str.replace(" sec", ""), errors="coerce")
        plt.figure()
        df["duration"].dropna().plot(kind="hist")
        plt.title("Call Duration")
        plt.savefig("duration.png")
        if show: plt.show()
        plt.close()

    def call_type_chart(self, show=True):
        plt.figure()
        self.filtered["type"].value_counts().plot(kind="bar")
        plt.title("Call Type")
        plt.savefig("bar.png")
        if show: plt.show()
        plt.close()

    def call_type_pie(self, show=True):
        plt.figure()
        self.filtered["type"].value_counts().plot(kind="pie", autopct="%1.1f%%")
        plt.title("Call Type Distribution")
        plt.savefig("pie.png")
        if show: plt.show()
        plt.close()

    def top5_contacts(self, show=True):
        plt.figure()
        self.filtered["number"].value_counts().head(5).plot(kind="bar")
        plt.title("Top Contacts")
        plt.savefig("top5.png")
        if show: plt.show()
        plt.close()

    def timeline_graph(self, show=True):
        df = self.filtered.copy()
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df.groupby(df["date"].dt.date).size().plot()
        plt.title("Timeline")
        plt.savefig("timeline.png")
        if show: plt.show()
        plt.close()

    # -------- FAKE LOCATIONS --------
    def generate_fake_locations(self, df):
        import numpy as np
        np.random.seed(42)
        df["latitude"] = 20 + np.random.rand(len(df)) * 10
        df["longitude"] = 75 + np.random.rand(len(df)) * 10
        return df

    # -------- MAP --------
    def plot_map(self):
        try:
            import folium, webbrowser

            df = self.filtered.copy()

            if "latitude" not in df.columns:
                df = self.generate_fake_locations(df)

            m = folium.Map(location=[df["latitude"].mean(), df["longitude"].mean()], zoom_start=5)

            for _, row in df.iterrows():
                folium.Marker(
                    [row["latitude"], row["longitude"]],
                    popup=f"{row.get('name','Unknown')} ({row.get('number','')})"
                ).add_to(m)

            m.save("call_map.html")
            webbrowser.open("call_map.html")

        except Exception as e:
            messagebox.showerror("Error", str(e))

    # -------- FORENSIC REPORT --------
    def export_report(self):
        try:
            from datetime import datetime

            # Generate all outputs
            self.duration_chart(False)
            self.call_type_chart(False)
            self.call_type_pie(False)
            self.top5_contacts(False)
            self.timeline_graph(False)
            self.plot_map()

            pdf = SimpleDocTemplate("CDR_Forensic_Report.pdf")
            styles = getSampleStyleSheet()
            elements = []

            now = datetime.now().strftime("%d %B %Y, %H:%M:%S")

            # HEADER
            elements.append(Paragraph("CDR FORENSIC ANALYSIS REPORT", styles['Title']))
            elements.append(Spacer(1, 10))
            elements.append(Paragraph(f"<b>Generated:</b> {now}", styles['Normal']))
            elements.append(Paragraph(f"<b>Total Records:</b> {len(self.filtered)}", styles['Normal']))
            elements.append(Spacer(1, 10))

            # SUBJECT
            vc = self.filtered["number"].value_counts()
            target = vc.idxmax()

            name = "Unknown"
            if "name" in self.filtered.columns:
                row = self.filtered[self.filtered["number"] == target]
                if not row.empty:
                    name = row.iloc[0]["name"]

            elements.append(Paragraph("<b>Subject Identification</b>", styles['Heading2']))
            elements.append(Paragraph(f"Number: {target}", styles['Normal']))
            elements.append(Paragraph(f"Name: {name}", styles['Normal']))
            elements.append(Spacer(1, 10))

            # FINDINGS
            elements.append(Paragraph("<b>Key Findings</b>", styles['Heading2']))
            elements.append(Paragraph(f"• Most frequent number: {target}", styles['Normal']))
            elements.append(Paragraph(f"• Total interactions: {vc.max()}", styles['Normal']))
            elements.append(Spacer(1, 10))

            # MAP NOTE
            elements.append(Paragraph("<b>Geospatial Evidence</b>", styles['Heading2']))
            elements.append(Paragraph("See 'call_map.html' for interactive map.", styles['Normal']))
            elements.append(Spacer(1, 10))

            # EVIDENCE IMAGES
            elements.append(Paragraph("<b>Visual Evidence</b>", styles['Heading2']))

            images = [
                ("Evidence 1: Duration", "duration.png"),
                ("Evidence 2: Call Type Bar", "bar.png"),
                ("Evidence 3: Call Type Pie", "pie.png"),
                ("Evidence 4: Top Contacts", "top5.png"),
                ("Evidence 5: Timeline", "timeline.png")
            ]

            for title, img in images:
                if os.path.exists(img):
                    elements.append(Paragraph(title, styles['Heading3']))
                    elements.append(Image(img, width=450, height=250))
                    elements.append(Spacer(1, 10))

            pdf.build(elements)

            messagebox.showinfo("Success", "Forensic Report Generated")

        except Exception as e:
            messagebox.showerror("Error", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = ModernCDRViewer(root)
    root.mainloop()