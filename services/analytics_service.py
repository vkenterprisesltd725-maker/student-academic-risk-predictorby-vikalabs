from typing import Dict, List, Any
from database.database import fetch_all, fetch_one

class AnalyticsService:
    @staticmethod
    def get_overview_stats(section=None) -> Dict[str, Any]:
        stats = {}
        
        where_clause = ""
        join_clause = ""
        params = ()
        if section and section != "All Sections":
            where_clause = "WHERE s.section = ?"
            join_clause = "JOIN students s ON p.student_id = s.student_id"
            params = (section,)
            
            row = fetch_one(f"SELECT COUNT(student_id) as c, AVG(attendance) as avg_att, AVG(internal_marks) as avg_int, AVG(previous_percentage) as avg_prev, AVG(study_hours) as avg_sh, SUM(backlogs) as sum_b FROM students WHERE section = ?", params)
        else:
            row = fetch_one(f"SELECT COUNT(student_id) as c, AVG(attendance) as avg_att, AVG(internal_marks) as avg_int, AVG(previous_percentage) as avg_prev, AVG(study_hours) as avg_sh, SUM(backlogs) as sum_b FROM students")

        if row:
            stats['total_students'] = row.get('c', 0)
            stats['avg_attendance'] = round(row.get('avg_att', 0) or 0, 1)
            stats['avg_internal_marks'] = round(row.get('avg_int', 0) or 0, 1)
            stats['avg_previous_percentage'] = round(row.get('avg_prev', 0) or 0, 1)
            stats['avg_study_hours'] = round(row.get('avg_sh', 0) or 0, 1)
            stats['total_backlogs'] = row.get('sum_b', 0) or 0
        else:
            stats.update({'total_students': 0, 'avg_attendance': 0, 'avg_internal_marks': 0, 'avg_previous_percentage': 0, 'avg_study_hours': 0, 'total_backlogs': 0})
            
        high_risk = fetch_one(f"SELECT COUNT(*) as c FROM predictions p {join_clause} {where_clause} AND p.risk_level = 'High'" if where_clause else "SELECT COUNT(*) as c FROM predictions WHERE risk_level = 'High'", params)
        med_risk = fetch_one(f"SELECT COUNT(*) as c FROM predictions p {join_clause} {where_clause} AND p.risk_level = 'Medium'" if where_clause else "SELECT COUNT(*) as c FROM predictions WHERE risk_level = 'Medium'", params)
        low_risk = fetch_one(f"SELECT COUNT(*) as c FROM predictions p {join_clause} {where_clause} AND p.risk_level = 'Low'" if where_clause else "SELECT COUNT(*) as c FROM predictions WHERE risk_level = 'Low'", params)
        
        stats['high_risk_count'] = high_risk['c'] if high_risk else 0
        stats['medium_risk_count'] = med_risk['c'] if med_risk else 0
        stats['low_risk_count'] = low_risk['c'] if low_risk else 0
        
        return stats

    @staticmethod
    def get_risk_distribution(section=None) -> List[Dict]:
        if section and section != "All Sections":
            return fetch_all("SELECT p.risk_level, COUNT(*) as count FROM predictions p JOIN students s ON p.student_id = s.student_id WHERE s.section = ? GROUP BY p.risk_level", (section,))
        return fetch_all("SELECT risk_level, COUNT(*) as count FROM predictions GROUP BY risk_level")

    @staticmethod
    def get_performance_distribution(section=None) -> List[Dict]:
        if section and section != "All Sections":
            return fetch_all("SELECT p.predicted_category, COUNT(*) as count FROM predictions p JOIN students s ON p.student_id = s.student_id WHERE s.section = ? GROUP BY p.predicted_category", (section,))
        return fetch_all("SELECT predicted_category, COUNT(*) as count FROM predictions GROUP BY predicted_category")

    @staticmethod
    def get_attendance_data(section=None) -> List[float]:
        if section and section != "All Sections":
            rows = fetch_all("SELECT attendance FROM students WHERE attendance IS NOT NULL AND section = ?", (section,))
        else:
            rows = fetch_all("SELECT attendance FROM students WHERE attendance IS NOT NULL")
        return [float(r['attendance']) for r in rows]

    @staticmethod
    def get_backlog_data(section=None) -> List[Dict]:
        if section and section != "All Sections":
            return fetch_all("SELECT backlogs, COUNT(*) as count FROM students WHERE section = ? GROUP BY backlogs ORDER BY backlogs ASC", (section,))
        return fetch_all("SELECT backlogs, COUNT(*) as count FROM students GROUP BY backlogs ORDER BY backlogs ASC")