from shift_sorting import get_daily_shifts

def calculate_hours(shift):
    start, end = shift.replace(":", ".").split("-")

    start_parts = start.split(".")
    end_parts = end.split(".")

    start_minutes = int(start_parts[0]) * 60
    end_minutes = int(end_parts[0]) * 60

    if len(start_parts) > 1:
        start_minutes += int(start_parts[1])

    if len(end_parts) > 1:
        end_minutes += int(end_parts[1])

    duration = end_minutes - start_minutes

    if duration < 0:
        duration += 24 * 60

    return duration / 60

def employee_schedule(df, employee_name):
    schedule = []
    total_hours = 0

    for day in df["KP"].dropna().unique():
        shifts = get_daily_shifts(df, day)

        if shifts is None:
            continue

        for employee, shift in shifts.items():
            name = employee.strip()

            if name[:2].upper() in ("R ", "C "):
                name = name[2:].strip()

            if name.lower() == employee_name.strip().lower():
                hours = calculate_hours(shift)

                schedule.append([int(day), shift, hours])

                total_hours += hours

    return schedule, total_hours