import sqlite3
from database.database import execute_query, fetch_all, fetch_one
from services.student_service import StudentService

class AttendanceService:
    @staticmethod
    def get_subjects():
        rows = fetch_all("SELECT name FROM subjects ORDER BY name")
        if not rows:
            return ["No subjects found"]
        return [r['name'] for r in rows]

    @staticmethod
    def add_subject(name: str):
        try:
            execute_query("INSERT INTO subjects (name) VALUES (?)", (name.strip(),))
            return True, "Subject added."
        except Exception as e:
            return False, "Subject already exists."

    @staticmethod
    def edit_subject(old_name: str, new_name: str):
        try:
            execute_query("UPDATE subjects SET name = ? WHERE name = ?", (new_name.strip(), old_name))
            # Also update attendance records to keep history consistent
            execute_query("UPDATE attendance_records SET subject = ? WHERE subject = ?", (new_name.strip(), old_name))
            return True, "Subject updated."
        except Exception as e:
            return False, str(e)

    @staticmethod
    def delete_subject(name: str):
        try:
            execute_query("DELETE FROM subjects WHERE name = ?", (name,))
            # Optionally delete attendance records for this subject
            execute_query("DELETE FROM attendance_records WHERE subject = ?", (name,))
            return True, "Subject deleted."
        except Exception as e:
            return False, str(e)

    @staticmethod
    def mark_attendance(student_id: str, date: str, subject: str, status: str):
        if status not in ["Present", "Absent"]:
            return False, "Invalid status. Must be Present or Absent."
            
        # Check if record already exists for this date and subject
        existing = fetch_one(
            "SELECT * FROM attendance_records WHERE student_id = ? AND date = ? AND subject = ?",
            (student_id, date, subject)
        )
        
        try:
            if existing:
                execute_query(
                    "UPDATE attendance_records SET status = ? WHERE record_id = ?",
                    (status, existing['record_id'])
                )
            else:
                execute_query(
                    "INSERT INTO attendance_records (student_id, date, subject, status) VALUES (?, ?, ?, ?)",
                    (student_id, date, subject, status)
                )
                
            # Recalculate total attendance percentage and update students table
            AttendanceService.update_overall_attendance(student_id)
            return True, "Attendance marked successfully."
        except Exception as e:
            return False, str(e)

    @staticmethod
    def get_student_attendance(student_id: str):
        return fetch_all(
            "SELECT date, subject, status FROM attendance_records WHERE student_id = ? ORDER BY date DESC",
            (student_id,)
        )

    @staticmethod
    def update_overall_attendance(student_id: str):
        records = AttendanceService.get_student_attendance(student_id)
        if not records:
            return
            
        total_classes = len(records)
        present_classes = sum(1 for r in records if r['status'] == 'Present')
        
        if total_classes > 0:
            percentage = round((present_classes / total_classes) * 100, 2)
            execute_query(
                "UPDATE students SET attendance = ? WHERE student_id = ?",
                (percentage, student_id)
            )

    @staticmethod
    def get_attendance_stats(student_id: str):
        records = AttendanceService.get_student_attendance(student_id)
        if not records:
            # Fallback to base attendance if no daily records exist yet
            student = StudentService.get_student(student_id)
            if student and student['attendance']:
                return {
                    "total_classes": 0,
                    "present": 0,
                    "absent": 0,
                    "percentage": student['attendance']
                }
            return None
            
        total = len(records)
        present = sum(1 for r in records if r['status'] == 'Present')
        absent = total - present
        percentage = round((present / total) * 100, 2)
        
        return {
            "total_classes": total,
            "present": present,
            "absent": absent,
            "percentage": percentage
        }
