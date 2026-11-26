import os
import sys
import time
import customtkinter as ctk
from PIL import ImageGrab
import app as main_app
from ui.session import session
from ui.prediction_view import PredictionView
from ui.analytics_view import AnalyticsView
from ui.report_view import ReportView
from ui.student_view import StudentView
from ui.dashboard import DashboardView
from ui.teacher_attendance_view import TeacherAttendanceView
from database.database import initialize_database
import tkinter.messagebox

# ── Output directory (flat images/ folder in project root) ─────────────────
OUT = "images"
os.makedirs(OUT, exist_ok=True)

def grab_tk_window(root, filepath):
    """Capture the exact bounding box of the Tk root window."""
    root.update_idletasks()
    root.update()
    time.sleep(0.6)

    x = root.winfo_rootx()
    y = root.winfo_rooty()
    w = root.winfo_width()
    h = root.winfo_height()

    if w <= 1 or h <= 1:
        w, h = 1200, 750
    if x < 0:
        x = 0
    if y < 0:
        y = 0

    try:
        img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
        img.save(filepath)
        print(f"  -> Saved: {filepath}")
    except Exception as e:
        print(f"  !! Screen grab failed: {e}")

def convert_pdf_to_png(pdf_path, png_path):
    try:
        import fitz
        doc = fitz.open(pdf_path)
        page = doc.load_page(0)
        pix = page.get_pixmap(dpi=150)
        pix.save(png_path)
        print(f"  -> Saved PDF screenshot: {png_path}")
    except Exception as e:
        print(f"  !! Error converting PDF: {e}")

def run_automation():
    print("=" * 60)
    print("  Starting automated screenshot capture.")
    print("  PLEASE DO NOT TOUCH MOUSE OR KEYBOARD.")
    print("=" * 60)
    initialize_database()
    app = main_app.App()

    # ── Step 1: Login page ─────────────────────────────────────────────────
    def step1_login():
        print("\n[1/11] Capturing Login screen...")
        grab_tk_window(app, f"{OUT}/01_login.png")
        app.current_frame.username_entry.delete(0, "end")
        app.current_frame.username_entry.insert(0, "admin")
        app.current_frame.password_entry.delete(0, "end")
        app.current_frame.password_entry.insert(0, "Admin@123")
        app.current_frame.handle_login()
        app.after(1200, step2_admin_dash)

    # ── Step 2: Admin Dashboard ────────────────────────────────────────────
    def step2_admin_dash():
        print("\n[2/11] Capturing Admin Dashboard...")
        if not isinstance(app.active_view, DashboardView):
            app.navigate("dashboard")
            app.update()
        grab_tk_window(app, f"{OUT}/02_admin_dashboard.png")
        app.navigate("students")
        app.after(1200, step3_student_mgmt)

    # ── Step 3: Student Management (with section filter) ───────────────────
    def step3_student_mgmt():
        print("\n[3/11] Capturing Student Management...")
        if not isinstance(app.active_view, StudentView):
            app.navigate("students")
            app.update()
        grab_tk_window(app, f"{OUT}/03_student_management.png")
        app.navigate("profile", student_id="STU0001")
        app.after(2000, step4_profile)

    # ── Step 4: Student Profile ────────────────────────────────────────────
    def step4_profile():
        print("\n[4/11] Capturing Student Profile...")
        if not isinstance(app.active_view, PredictionView):
            app.navigate("profile", student_id="STU0001")
            app.update()
        grab_tk_window(app, f"{OUT}/04_student_profile.png")
        app.active_view.run_prediction()
        app.update()
        time.sleep(1.2)
        app.after(500, step5_prediction)

    # ── Step 5: ML Prediction result ──────────────────────────────────────
    def step5_prediction():
        print("\n[5/11] Capturing ML Prediction result...")
        if not isinstance(app.active_view, PredictionView):
            app.navigate("profile", student_id="STU0001")
            app.update()
        grab_tk_window(app, f"{OUT}/05_ml_prediction.png")
        app.after(500, step6_risk)

    # ── Step 6: Risk Analysis (scroll down) ───────────────────────────────
    def step6_risk():
        print("\n[6/11] Capturing Risk Analysis...")
        if not isinstance(app.active_view, PredictionView):
            app.navigate("profile", student_id="STU0001")
            app.update()
        try:
            app.active_view.content_frame._parent_canvas.yview_moveto(0.4)
            app.update()
            time.sleep(0.5)
        except Exception:
            pass
        grab_tk_window(app, f"{OUT}/06_risk_analysis.png")
        app.after(500, step7_recommendations)

    # ── Step 7: Recommendations (scroll further) ──────────────────────────
    def step7_recommendations():
        print("\n[7/11] Capturing Recommendations...")
        if not isinstance(app.active_view, PredictionView):
            app.navigate("profile", student_id="STU0001")
            app.update()
        try:
            app.active_view.content_frame._parent_canvas.yview_moveto(1.0)
            app.update()
            time.sleep(0.5)
        except Exception:
            pass
        grab_tk_window(app, f"{OUT}/07_recommendations.png")
        app.navigate("analytics")
        app.after(2000, step8_analytics)

    # ── Step 8: Analytics (section filter visible) ────────────────────────
    def step8_analytics():
        print("\n[8/11] Capturing Analytics Dashboard...")
        if not isinstance(app.active_view, AnalyticsView):
            app.navigate("analytics")
            app.update()
        grab_tk_window(app, f"{OUT}/08_analytics.png")
        app.navigate("attendance")
        app.after(1200, step9_attendance)

    # ── Step 9: Teacher Attendance view ───────────────────────────────────
    def step9_attendance():
        print("\n[9/11] Capturing Teacher Attendance / Section Management...")
        if not isinstance(app.active_view, TeacherAttendanceView):
            app.navigate("attendance")
            app.update()
        grab_tk_window(app, f"{OUT}/09_attendance.png")
        app.navigate("reports")
        app.after(1200, step10_reports)

    # ── Step 10: Report generation ────────────────────────────────────────
    def step10_reports():
        print("\n[10/11] Capturing Report Generation...")
        if not isinstance(app.active_view, ReportView):
            app.navigate("reports")
            app.update()
        app.active_view.student_entry.insert(0, "STU0001")
        app.update()

        original_askyesno = tkinter.messagebox.askyesno
        tkinter.messagebox.askyesno = lambda *a, **kw: False
        try:
            app.active_view.generate_report()
            app.update()
            time.sleep(1.0)
            pdf_path = os.path.abspath("reports/STU0001_performance_report.pdf")
            if os.path.exists(pdf_path):
                convert_pdf_to_png(pdf_path, f"{OUT}/10_generated_report.png")
        finally:
            tkinter.messagebox.askyesno = original_askyesno

        app.navigate("logout")
        app.after(1200, step11_student_login)

    # ── Step 11: Student login + dashboard ────────────────────────────────
    def step11_student_login():
        print("\n[11/11] Logging in as Student, capturing dashboard...")
        app.current_frame.username_entry.delete(0, "end")
        app.current_frame.username_entry.insert(0, "STU0001")
        app.current_frame.password_entry.delete(0, "end")
        app.current_frame.password_entry.insert(0, "STU0001")
        app.current_frame.handle_login()
        app.after(1500, step11_student_dash)

    def step11_student_dash():
        grab_tk_window(app, f"{OUT}/11_student_dashboard.png")
        print("\n" + "=" * 60)
        print("  All 11 screenshots captured in images/ folder.")
        print("  Closing application...")
        print("=" * 60)
        os._exit(0)

    app.after(1000, step1_login)
    app.mainloop()

if __name__ == "__main__":
    # Delete old images first
    import glob
    old = glob.glob("images/*.png")
    for f in old:
        try:
            os.remove(f)
        except Exception:
            pass
    print(f"Deleted {len(old)} old screenshot(s).")
    run_automation()
