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

    seen_sessions = set()

    with open(path, newline="", encoding="utf-8-sig") as csvfile:
        reader = csv.DictReader(csvfile)

        if reader.fieldnames is None:
            raise ValueError("CSV file is empty or missing a header row")

        required_columns = ("student_id", "date", "status")

        for column in required_columns:
            if column not in reader.fieldnames:
                raise ValueError(f"Missing required column: {column}")

        for row in reader:
            student_id = row["student_id"].strip()
            date = row["date"].strip()

            session_key = (student_id, date)
            if session_key in seen_sessions:
                raise ValueError(
                    f"Duplicate attendance record for student_id={student_id!r}, date={date!r}"
                )
            seen_sessions.add(session_key)

            status = row["status"].strip().lower()

            # Ensure the student exists even if all sessions are excused.
            attendance[student_id]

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

        if eligible == 0:
            results[student_id] = {
                "attendance_percentage": None,
                "below_threshold": False,
            }
        else:
            percentage = (attended / eligible) * 100
            results[student_id] = {
                "attendance_percentage": round(percentage, 2),
                "below_threshold": percentage < threshold,
            }

    return results