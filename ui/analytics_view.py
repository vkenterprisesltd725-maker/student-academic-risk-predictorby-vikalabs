import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from ui.theme import Theme
from services.analytics_service import AnalyticsService
from services.student_service import StudentService

class AnalyticsView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=(0, 20))
        
        self.title = ctk.CTkLabel(header, text="Analytics Dashboard", font=Theme.HEADER_FONT)
        self.title.pack(side="left")
        
        self.section_var = ctk.StringVar(value="All Sections")
        self.section_dropdown = ctk.CTkOptionMenu(header, variable=self.section_var, command=lambda _: self.load_charts())
        self.section_dropdown.pack(side="right", padx=10)
        
        ctk.CTkLabel(header, text="Filter by Section:").pack(side="right", padx=5)
        
        self.chart_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.chart_frame.pack(fill="both", expand=True)
        
        self.update_sections()
        self.load_charts()
        
    def update_sections(self):
        sections = StudentService.get_sections()
        vals = ["All Sections"] + sections
        self.section_dropdown.configure(values=vals)
        if self.section_var.get() not in vals:
            self.section_var.set("All Sections")
        
    def load_charts(self):
        for widget in self.chart_frame.winfo_children():
            widget.destroy()
            
        sec = self.section_var.get()
        risk_data = AnalyticsService.get_risk_distribution(sec)
        perf_data = AnalyticsService.get_performance_distribution(sec)
        att_data = AnalyticsService.get_attendance_data(sec)
        backlog_data = AnalyticsService.get_backlog_data(sec)
        
        if not risk_data and not perf_data and not att_data:
            ctk.CTkLabel(self.chart_frame, text="No sufficient data available.").pack()
            return
            
        fig, axs = plt.subplots(2, 2, figsize=(10, 8))
        
        if risk_data:
            labels = [d['risk_level'] for d in risk_data]
            sizes = [d['count'] for d in risk_data]
            colors = [Theme.DANGER if l == 'High' else (Theme.WARNING if l == 'Medium' else Theme.SUCCESS) for l in labels]
            axs[0, 0].pie(sizes, labels=labels, autopct='%1.1f%%', colors=colors, startangle=90)
            axs[0, 0].set_title("Academic Risk Distribution")
        else:
            axs[0, 0].text(0.5, 0.5, "No Data", ha='center')
        
        if perf_data:
            perf_labels = [d['predicted_category'] for d in perf_data]
            perf_sizes = [d['count'] for d in perf_data]
            axs[0, 1].bar(perf_labels, perf_sizes, color=Theme.PRIMARY)
            axs[0, 1].set_title("Performance Distribution")
            axs[0, 1].tick_params(axis='x', rotation=15)
        else:
            axs[0, 1].text(0.5, 0.5, "No Data", ha='center')
            
        if att_data:
            axs[1, 0].hist(att_data, bins=10, color='skyblue', edgecolor='black')
            axs[1, 0].set_title("Attendance Distribution")
            axs[1, 0].set_xlabel("Attendance %")
            axs[1, 0].set_ylabel("Students")
        else:
            axs[1, 0].text(0.5, 0.5, "No Data", ha='center')
            
        if backlog_data:
            b_labels = [str(d['backlogs']) for d in backlog_data]
            b_sizes = [d['count'] for d in backlog_data]
            axs[1, 1].bar(b_labels, b_sizes, color='coral', edgecolor='black')
            axs[1, 1].set_title("Backlog Distribution")
            axs[1, 1].set_xlabel("Number of Backlogs")
            axs[1, 1].set_ylabel("Students")
        else:
            axs[1, 1].text(0.5, 0.5, "No Data", ha='center')
            
        fig.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)