import re

with open('ui/student_view.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Implement ManageSectionsModal
modal_code = """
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
"""

content = content.replace("class AddStudentModal", modal_code + "\nclass AddStudentModal")

# 2. Update AddStudentModal and EditStudentModal to use OptionMenu for section
for modal in ["AddStudentModal", "EditStudentModal"]:
    # Replace the text entry loop logic
    find_loop = """        for label_text, key in fields:
            row = ctk.CTkFrame(self.scroll, fg_color="transparent")
            row.pack(fill="x", pady=5)
            ctk.CTkLabel(row, text=label_text, width=200, anchor="w").pack(side="left")
            entry = ctk.CTkEntry(row, width=300)
            entry.pack(side="left", padx=10)
            self.entries[key] = entry"""
    
    replace_loop = """        sections = StudentService.get_sections()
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
            self.entries[key] = entry"""
    content = content.replace(find_loop, replace_loop)

# 3. Add Manage Sections button to StudentView and update dynamic section_dropdown loading
find_dropdown = """        self.section_var = ctk.StringVar(value="All Sections")
        self.section_dropdown = ctk.CTkOptionMenu(self.header_frame, values=["All Sections", "A", "B", "C", "D"], variable=self.section_var, command=lambda _: self.filter_data(None), width=120)
        self.section_dropdown.pack(side="left", padx=10)"""

replace_dropdown = """        self.section_var = ctk.StringVar(value="All Sections")
        self.section_dropdown = ctk.CTkOptionMenu(self.header_frame, variable=self.section_var, command=lambda _: self.filter_data(None), width=120)
        self.section_dropdown.pack(side="left", padx=10)
        
        self.manage_sec_btn = ctk.CTkButton(self.header_frame, text="Manage Sections", width=100, command=self.manage_sections)
        self.manage_sec_btn.pack(side="left", padx=5)"""

content = content.replace(find_dropdown, replace_dropdown)

# 4. Add manage_sections and reload_sections methods to StudentView
find_load_data = """    def load_data(self):
        self.all_students = StudentService.get_all_students()
        self.populate_tree(self.all_students)"""

replace_load_data = """    def load_data(self):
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
        ManageSectionsModal(self, self.load_data)"""

content = content.replace(find_load_data, replace_load_data)

# 5. Fix `get()` vs OptionMenu in load_existing_data for EditStudentModal
find_load_existing = """    def load_existing_data(self):
        student = StudentService.get_student(self.student_id)
        if student:
            for key, entry in self.entries.items():
                entry.insert(0, str(student.get(key, '')))"""

replace_load_existing = """    def load_existing_data(self):
        student = StudentService.get_student(self.student_id)
        if student:
            for key, entry in self.entries.items():
                val = str(student.get(key, ''))
                if key == 'section':
                    entry.set(val)
                else:
                    entry.insert(0, val)"""
content = content.replace(find_load_existing, replace_load_existing)


with open('ui/student_view.py', 'w', encoding='utf-8') as f:
    f.write(content)
