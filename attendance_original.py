
import csv
from collections import defaultdict


def summarize(path, threshold=75):
    """
    Read an attendance CSV and return attendance statistics per student.

    Parameters
    ----------
    path : str
        Path to CSV file containing columns:
        student_id, date, status
    threshold : float, optional
        Minimum attendance percentage required. Default is 75.

    Returns
    -------
    dict
        {
            student_id: {
                "attendance_percentage": float,
                "below_threshold": bool
            },
            ...
        }

    Rules
    -----
    - present: attended
    - late: attended
    - absent: not attended
    - excused: excluded from attendance calculations
    """
    attendance = defaultdict(lambda: {"attended": 0, "eligible": 0})

    with open(path, newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)

        for row in reader:
            student_id = row["student_id"]
            status = row["status"].strip().lower()

            if status == "excused":
                continue

            attendance[student_id]["eligible"] += 1

            if status in {"present", "late"}:
                attendance[student_id]["attended"] += 1
            elif status != "absent":
                raise ValueError(f"Unknown status: {status}")

    results = {}

    for student_id, counts in attendance.items():
        eligible = counts["eligible"]
        attended = counts["attended"]

        percentage = (
            (attended / eligible) * 100 if eligible > 0 else 0.0
        )

        results[student_id] = {
            "attendance_percentage": round(percentage, 2),
            "below_threshold": percentage < threshold,
        }

    return results