import customtkinter as ctk
from tkinter import messagebox, simpledialog
from datetime import datetime
from ui.theme import Theme
from services.student_service import StudentService
from services.attendance_service import AttendanceService

class TeacherAttendanceView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        # Header
        self.title = ctk.CTkLabel(self, text="Mark Daily & Subject-Wise Attendance", font=Theme.HEADER_FONT)
        self.title.pack(anchor="w", pady=(0, 20))
        
        # Form Container
        self.form_frame = ctk.CTkFrame(self)
        self.form_frame.pack(fill="x", pady=10, padx=10)
        
        # Grid layout for form
        self.form_frame.grid_columnconfigure(0, weight=1)
        self.form_frame.grid_columnconfigure(1, weight=1)
        self.form_frame.grid_columnconfigure(2, weight=1)
        self.form_frame.grid_columnconfigure(3, weight=1)
        self.form_frame.grid_columnconfigure(4, weight=1)

        # Date
        ctk.CTkLabel(self.form_frame, text="Date (YYYY-MM-DD):", font=Theme.NORMAL_FONT).grid(row=0, column=0, padx=10, pady=10, sticky="e")
        self.date_entry = ctk.CTkEntry(self.form_frame, width=150)
        self.date_entry.insert(0, datetime.today().strftime('%Y-%m-%d'))
        self.date_entry.grid(row=0, column=1, padx=10, pady=10, sticky="w")
        
        # Subject
        ctk.CTkLabel(self.form_frame, text="Subject:", font=Theme.NORMAL_FONT).grid(row=0, column=2, padx=10, pady=10, sticky="e")
        self.subject_var = ctk.StringVar()
        self.subject_dropdown = ctk.CTkOptionMenu(self.form_frame, variable=self.subject_var, width=180)
        self.subject_dropdown.grid(row=0, column=3, padx=10, pady=10, sticky="w")
        
        self.manage_subj_btn = ctk.CTkButton(self.form_frame, text="Manage Subjects", width=120, command=self.open_manage_subjects)
        self.manage_subj_btn.grid(row=0, column=4, padx=10, pady=10, sticky="w")
        
        self.refresh_subjects()
        
        # Controls
        self.controls_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.controls_frame.pack(fill="x", pady=10)
        
        self.load_btn = ctk.CTkButton(self.controls_frame, text="Load Students", command=self.load_students)
        self.load_btn.pack(side="left", padx=10)

        self.save_btn = ctk.CTkButton(self.controls_frame, text="Save Attendance", fg_color=Theme.SUCCESS, hover_color="#27ae60", command=self.save_attendance)
        self.save_btn.pack(side="right", padx=10)
        
        # Students List
        self.list_frame = ctk.CTkScrollableFrame(self)
        self.list_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.student_vars = {}
        
    def refresh_subjects(self):
        subjects = AttendanceService.get_subjects()
        self.subject_dropdown.configure(values=subjects)
        if subjects and subjects[0] != "No subjects found":
            self.subject_var.set(subjects[0])
            
    def open_manage_subjects(self):
        ManageSubjectsModal(self, self.refresh_subjects)
        
    def load_students(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        self.student_vars.clear()
        
        students = StudentService.get_all_students()
        
        if not students:
            ctk.CTkLabel(self.list_frame, text="No students found.").pack(pady=20)
            return
            
        header_frame = ctk.CTkFrame(self.list_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(header_frame, text="Student ID", font=Theme.TITLE_FONT, width=100).pack(side="left", padx=10)
        ctk.CTkLabel(header_frame, text="Name", font=Theme.TITLE_FONT, width=200).pack(side="left", padx=10)
        ctk.CTkLabel(header_frame, text="Status", font=Theme.TITLE_FONT, width=150).pack(side="left", padx=10)
        
        for student in students:
            row = ctk.CTkFrame(self.list_frame)
            row.pack(fill="x", pady=2, padx=5)
            
            sid = student['student_id']
            ctk.CTkLabel(row, text=sid, width=100).pack(side="left", padx=10)
            ctk.CTkLabel(row, text=student['name'], width=200, anchor="w").pack(side="left", padx=10)
            
            status_var = ctk.StringVar(value="Present")
            self.student_vars[sid] = status_var
            
            present_rb = ctk.CTkRadioButton(row, text="Present", variable=status_var, value="Present", width=80)
            present_rb.pack(side="left", padx=5)
            
            absent_rb = ctk.CTkRadioButton(row, text="Absent", variable=status_var, value="Absent", width=80)
            absent_rb.pack(side="left", padx=5)
            
    def save_attendance(self):
        if not self.student_vars:
            messagebox.showwarning("Warning", "No students loaded.")
            return
            
        date_val = self.date_entry.get().strip()
        subject_val = self.subject_var.get()
        
        if not date_val or subject_val == "No subjects found":
            messagebox.showerror("Error", "Please enter a valid date and subject.")
            return
            
        success_count = 0
        for sid, var in self.student_vars.items():
            status = var.get()
            success, msg = AttendanceService.mark_attendance(sid, date_val, subject_val, status)
            if success:
                success_count += 1
                
        messagebox.showinfo("Success", f"Attendance saved successfully for {success_count} students.\nOverall percentages updated.")


class ManageSubjectsModal(ctk.CTkToplevel):
    def __init__(self, master, refresh_callback):
        super().__init__(master)
        self.title("Manage Subjects")
        self.geometry("400x500")
        self.transient(master)
        self.grab_set()
        
        self.refresh_callback = refresh_callback
        
        ctk.CTkLabel(self, text="Subjects", font=Theme.HEADER_FONT).pack(pady=10)
        
        # Add frame
        add_frame = ctk.CTkFrame(self, fg_color="transparent")
        add_frame.pack(fill="x", padx=20, pady=10)
        
        self.new_sub_entry = ctk.CTkEntry(add_frame, placeholder_text="New Subject Name", width=200)
        self.new_sub_entry.pack(side="left", padx=5)
        
        ctk.CTkButton(add_frame, text="Add", width=80, command=self.add_subject).pack(side="left", padx=5)
        
        self.list_frame = ctk.CTkScrollableFrame(self)
        self.list_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        self.load_subjects()
        
    def load_subjects(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()
            
        subjects = AttendanceService.get_subjects()
        if not subjects or subjects[0] == "No subjects found":
            ctk.CTkLabel(self.list_frame, text="No subjects.").pack(pady=10)
            return
            
        for subj in subjects:
            row = ctk.CTkFrame(self.list_frame)
            row.pack(fill="x", pady=2)
            
            ctk.CTkLabel(row, text=subj, anchor="w").pack(side="left", padx=10, fill="x", expand=True)
            
            ctk.CTkButton(row, text="Edit", width=50, command=lambda s=subj: self.edit_subject(s)).pack(side="left", padx=2)
            ctk.CTkButton(row, text="Del", width=50, fg_color=Theme.DANGER, hover_color="#c0392b", command=lambda s=subj: self.delete_subject(s)).pack(side="left", padx=2)
            
    def add_subject(self):
        name = self.new_sub_entry.get().strip()
        if not name: return
        success, msg = AttendanceService.add_subject(name)
        if success:
            self.new_sub_entry.delete(0, 'end')
            self.load_subjects()
            self.refresh_callback()
        else:
            messagebox.showerror("Error", msg)
            
    def edit_subject(self, old_name):
        new_name = simpledialog.askstring("Edit Subject", "Enter new subject name:", initialvalue=old_name)
        if new_name and new_name.strip() and new_name.strip() != old_name:
            success, msg = AttendanceService.edit_subject(old_name, new_name.strip())
            if success:
                self.load_subjects()
                self.refresh_callback()
            else:
                messagebox.showerror("Error", msg)
                
    def delete_subject(self, name):
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{name}'?"):
            success, msg = AttendanceService.delete_subject(name)
            if success:
                self.load_subjects()
                self.refresh_callback()
            else:
                messagebox.showerror("Error", msg)
