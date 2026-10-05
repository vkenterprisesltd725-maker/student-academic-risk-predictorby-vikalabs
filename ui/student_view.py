import customtkinter as ctk
import tkinter.ttk as ttk
from tkinter import messagebox
from ui.theme import Theme
from services.student_service import StudentService


class ManageSectionsModal(ctk.CTkToplevel):
    def __init__(self, master, refresh_callback, **kwargs):
        super().__init__(master, **kwargs)
        self.refresh_callback = refresh_callback
        self.title("Manage Sections")
        self.geometry("400x500")
        self.grab_set()
        
        self.scroll = ctk.CTkScrollableFrame(self)
        self.scroll.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.add_frame = ctk.CTkFrame(self.scroll, fg_color="transparent")
        self.add_frame.pack(fill="x", pady=(0, 20))
        
        self.new_sec_entry = ctk.CTkEntry(self.add_frame, placeholder_text="New Section Name (e.g. E)")
        self.new_sec_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.add_btn = ctk.CTkButton(self.add_frame, text="Add", width=60, command=self.add_section)
        self.add_btn.pack(side="right")
        
        self.list_frame = ctk.CTkFrame(self.scroll, fg_color="transparent")
        self.list_frame.pack(fill="both", expand=True)
        
        self.load_sections()
        
    def load_sections(self):
        for w in self.list_frame.winfo_children():
            w.destroy()
            
        sections = StudentService.get_sections()
        for sec in sections:
            row = ctk.CTkFrame(self.list_frame, fg_color=Theme.CARD_BG_LIGHT)
            row.pack(fill="x", pady=2)
            
            ctk.CTkLabel(row, text=sec).pack(side="left", padx=10)
            
            del_btn = ctk.CTkButton(row, text="Del", width=40, fg_color=Theme.DANGER, hover_color="#c0392b",
                                  command=lambda s=sec: self.delete_section(s))
            del_btn.pack(side="right", padx=5, pady=5)
            
    def add_section(self):
        val = self.new_sec_entry.get().strip()
        if not val:
            return
        success, msg = StudentService.add_section(val)
        if success:
            self.new_sec_entry.delete(0, 'end')
            self.load_sections()
            self.refresh_callback()
        else:
            messagebox.showerror("Error", msg, parent=self)
            
    def delete_section(self, sec):
        if messagebox.askyesno("Confirm", f"Delete section '{sec}'?", parent=self):
            success, msg = StudentService.delete_section(sec)
            if success:
                self.load_sections()
                self.refresh_callback()
            else:
                messagebox.showerror("Error", msg, parent=self)

class AddStudentModal(ctk.CTkToplevel):
    def __init__(self, master, refresh_callback, **kwargs):
        super().__init__(master, **kwargs)
        self.refresh_callback = refresh_callback
        self.title("Add New Student")
        self.geometry("600x700")
        self.grab_set()
        
        self.scroll = ctk.CTkScrollableFrame(self)
        self.scroll.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.entries = {}
        
        fields = [
            ("Student ID (e.g. STU9999)", "student_id"),
            ("Name", "name"),
            ("Age", "age"),
            ("Gender (Male/Female/Other)", "gender"),
            ("Department", "department"),
            ("Semester (1-8)", "semester"),
            ("Section (e.g. A, B, C)", "section"),
            ("Attendance %", "attendance"),
            ("Internal Marks %", "internal_marks"),
            ("Assignment Marks %", "assignment_marks"),
            ("Previous Percentage %", "previous_percentage"),
            ("Study Hours (per week)", "study_hours"),
            ("Assignment Completion %", "assignment_completion"),
            ("Participation %", "participation"),
            ("Backlogs", "backlogs"),
            ("Extracurricular (Yes/No)", "extracurricular")
        ]
        
        sections = StudentService.get_sections()
        if not sections: sections = ["A"]
        
        for label_text, key in fields:
            row = ctk.CTkFrame(self.scroll, fg_color="transparent")
            row.pack(fill="x", pady=5)
            ctk.CTkLabel(row, text=label_text, width=200, anchor="w").pack(side="left")
            if key == 'section':
                entry = ctk.CTkOptionMenu(row, values=sections, width=300)
            else:
                entry = ctk.CTkEntry(row, width=300)
            entry.pack(side="left", padx=10)
            self.entries[key] = entry
            
        self.save_btn = ctk.CTkButton(self.scroll, text="Save Student", font=Theme.TITLE_FONT, command=self.save_student)
        self.save_btn.pack(pady=30)
        
    def save_student(self):
        try:
            data = {
                "student_id": self.entries["student_id"].get().strip(),
                "name": self.entries["name"].get().strip(),
                "age": int(self.entries["age"].get().strip() or 0),
                "gender": self.entries["gender"].get().strip(),
                "department": self.entries["department"].get().strip(),
                "semester": int(self.entries["semester"].get().strip() or 0),
                "section": self.entries["section"].get().strip().upper() or "A",
                "attendance": float(self.entries["attendance"].get().strip() or 0),
                "internal_marks": float(self.entries["internal_marks"].get().strip() or 0),
                "assignment_marks": float(self.entries["assignment_marks"].get().strip() or 0),
                "previous_percentage": float(self.entries["previous_percentage"].get().strip() or 0),
                "study_hours": float(self.entries["study_hours"].get().strip() or 0),
                "assignment_completion": float(self.entries["assignment_completion"].get().strip() or 0),
                "participation": float(self.entries["participation"].get().strip() or 0),
                "backlogs": int(self.entries["backlogs"].get().strip() or 0),
                "extracurricular": self.entries["extracurricular"].get().strip()
            }
        except ValueError:
            messagebox.showerror("Validation Error", "Please enter valid numbers for numeric fields.", parent=self)
            return
            
        success, msg = StudentService.create_student(data)
        if success:
            messagebox.showinfo("Success", "Student added successfully!", parent=self)
            self.refresh_callback()
            self.destroy()
        else:
            messagebox.showerror("Error", msg, parent=self)

class EditStudentModal(ctk.CTkToplevel):
    def __init__(self, master, student_id, refresh_callback, **kwargs):
        super().__init__(master, **kwargs)
        self.refresh_callback = refresh_callback
        self.student_id = student_id
        self.title(f"Edit Student: {student_id}")
        self.geometry("600x700")
        self.grab_set()
        
        self.scroll = ctk.CTkScrollableFrame(self)
        self.scroll.pack(fill="both", expand=True, padx=20, pady=20)
        self.entries = {}
        
        fields = [
            ("Name", "name"),
            ("Age", "age"),
            ("Gender (Male/Female/Other)", "gender"),
            ("Department", "department"),
            ("Semester (1-8)", "semester"),
            ("Section (e.g. A, B, C)", "section"),
            ("Attendance %", "attendance"),
            ("Internal Marks %", "internal_marks"),
            ("Assignment Marks %", "assignment_marks"),
            ("Previous Percentage %", "previous_percentage"),
            ("Study Hours (per week)", "study_hours"),
            ("Assignment Completion %", "assignment_completion"),
            ("Participation %", "participation"),
            ("Backlogs", "backlogs"),
            ("Extracurricular (Yes/No)", "extracurricular")
        ]
        
        sections = StudentService.get_sections()
        if not sections: sections = ["A"]
        
        for label_text, key in fields:
            row = ctk.CTkFrame(self.scroll, fg_color="transparent")
            row.pack(fill="x", pady=5)
            ctk.CTkLabel(row, text=label_text, width=200, anchor="w").pack(side="left")
            if key == 'section':
                entry = ctk.CTkOptionMenu(row, values=sections, width=300)
            else:
                entry = ctk.CTkEntry(row, width=300)
            entry.pack(side="left", padx=10)
            self.entries[key] = entry
            
        self.load_existing_data()
            
        self.save_btn = ctk.CTkButton(self.scroll, text="Update Student", font=Theme.TITLE_FONT, command=self.update_student)
        self.save_btn.pack(pady=30)
        
    def load_existing_data(self):
        student = StudentService.get_student(self.student_id)
        if student:
            for key, entry in self.entries.items():
                val = str(student.get(key, ''))
                if key == 'section':
                    entry.set(val)
                else:
                    entry.insert(0, val)
                
    def update_student(self):
        try:
            data = {
                "student_id": self.student_id,
                "name": self.entries["name"].get().strip(),
                "age": int(self.entries["age"].get().strip() or 0),
                "gender": self.entries["gender"].get().strip(),
                "department": self.entries["department"].get().strip(),
                "semester": int(self.entries["semester"].get().strip() or 0),
                "section": self.entries["section"].get().strip().upper() or "A",
                "attendance": float(self.entries["attendance"].get().strip() or 0),
                "internal_marks": float(self.entries["internal_marks"].get().strip() or 0),
                "assignment_marks": float(self.entries["assignment_marks"].get().strip() or 0),
                "previous_percentage": float(self.entries["previous_percentage"].get().strip() or 0),
                "study_hours": float(self.entries["study_hours"].get().strip() or 0),
                "assignment_completion": float(self.entries["assignment_completion"].get().strip() or 0),
                "participation": float(self.entries["participation"].get().strip() or 0),
                "backlogs": int(self.entries["backlogs"].get().strip() or 0),
                "extracurricular": self.entries["extracurricular"].get().strip()
            }
        except ValueError:
            messagebox.showerror("Validation Error", "Please enter valid numbers for numeric fields.", parent=self)
            return
            
        success, msg = StudentService.update_student(self.student_id, data)
        if success:
            messagebox.showinfo("Success", "Student updated successfully!", parent=self)
            self.refresh_callback()
            self.destroy()
        else:
            messagebox.showerror("Error", msg, parent=self)

class StudentView(ctk.CTkFrame):
    def __init__(self, master, switch_to_profile, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.switch_to_profile = switch_to_profile
        
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.pack(fill="x", pady=(0, 20))
        
        self.title = ctk.CTkLabel(self.header_frame, text="Student Management", font=Theme.HEADER_FONT)
        self.title.pack(side="left")
        
        self.search_entry = ctk.CTkEntry(self.header_frame, placeholder_text="Search ID or Name...")
        self.search_entry.pack(side="left", padx=20)
        self.search_entry.bind("<KeyRelease>", self.filter_data)
        
        self.section_var = ctk.StringVar(value="All Sections")
        self.section_dropdown = ctk.CTkOptionMenu(self.header_frame, variable=self.section_var, command=lambda _: self.filter_data(None), width=120)
        self.section_dropdown.pack(side="left", padx=10)
        
        self.manage_sec_btn = ctk.CTkButton(self.header_frame, text="Manage Sections", width=100, command=self.manage_sections)
        self.manage_sec_btn.pack(side="left", padx=5)
        
        self.view_btn = ctk.CTkButton(self.header_frame, text="View Profile", command=self.view_profile)
        self.view_btn.pack(side="right")
        
        self.edit_btn = ctk.CTkButton(self.header_frame, text="Edit", width=80, fg_color=Theme.WARNING, hover_color="#d35400", command=self.edit_student)
        self.edit_btn.pack(side="right", padx=5)
        
        self.del_btn = ctk.CTkButton(self.header_frame, text="Delete", width=80, fg_color=Theme.DANGER, hover_color="#c0392b", command=self.delete_student)
        self.del_btn.pack(side="right", padx=5)
        
        self.add_btn = ctk.CTkButton(self.header_frame, text="Add Student", fg_color=Theme.SUCCESS, hover_color="#27ae60", command=self.add_student)
        self.add_btn.pack(side="right", padx=10)
        
        # Table Frame
        self.table_frame = ctk.CTkFrame(self)
        self.table_frame.pack(fill="both", expand=True)
        
        # Treeview Configuration
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background=Theme.CARD_BG_LIGHT, foreground=Theme.TEXT_LIGHT, rowheight=30, fieldbackground=Theme.CARD_BG_LIGHT)
        style.map('Treeview', background=[('selected', Theme.PRIMARY)])
        
        columns = ("id", "name", "dept", "sem", "sec", "attendance", "marks", "backlogs")
        self.tree = ttk.Treeview(self.table_frame, columns=columns, show="headings", selectmode="browse")
        
        self.tree.heading("id", text="Student ID")
        self.tree.heading("name", text="Name")
        self.tree.heading("dept", text="Department")
        self.tree.heading("sem", text="Semester")
        self.tree.heading("sec", text="Section")
        self.tree.heading("attendance", text="Attendance %")
        self.tree.heading("marks", text="Internal Marks %")
        self.tree.heading("backlogs", text="Backlogs")
        
        self.tree.column("id", width=100)
        self.tree.column("name", width=200)
        self.tree.column("sem", width=80)
        self.tree.column("sec", width=80)
        
        scrollbar = ttk.Scrollbar(self.table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.all_students = []
        self.load_data()
        
    def load_data(self):
        self.reload_sections()
        self.all_students = StudentService.get_all_students()
        self.populate_tree(self.all_students)
        
    def reload_sections(self):
        sections = StudentService.get_sections()
        vals = ["All Sections"] + sections
        self.section_dropdown.configure(values=vals)
        if self.section_var.get() not in vals:
            self.section_var.set("All Sections")
            
    def manage_sections(self):
        ManageSectionsModal(self, self.load_data)
        
    def populate_tree(self, data):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for s in data:
            self.tree.insert("", "end", values=(s['student_id'], s['name'], s['department'], s['semester'], s.get('section', 'A'), s['attendance'], s['internal_marks'], s['backlogs']))

    def filter_data(self, event):
        query = self.search_entry.get().lower()
        selected_section = self.section_var.get()
        filtered = []
        for s in self.all_students:
            match_query = query in s['student_id'].lower() or query in s['name'].lower()
            match_section = selected_section == "All Sections" or s.get('section', 'A') == selected_section
            if match_query and match_section:
                filtered.append(s)
        self.populate_tree(filtered)
        
    def view_profile(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a student.")
            return
        
        student_id = self.tree.item(selected[0])['values'][0]
        self.switch_to_profile(student_id)
        
    def add_student(self):
        AddStudentModal(self, self.load_data)
        
    def edit_student(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a student.")
            return
        student_id = self.tree.item(selected[0])['values'][0]
        EditStudentModal(self, student_id, self.load_data)
        
    def delete_student(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a student.")
            return
        student_id = self.tree.item(selected[0])['values'][0]
        if messagebox.askyesno("Confirm", f"Are you sure you want to permanently delete student {student_id}?"):
            success, msg = StudentService.delete_student(student_id)
            if success:
                self.load_data()
            else:
                messagebox.showerror("Error", msg)
