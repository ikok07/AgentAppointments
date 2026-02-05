import datetime
from datetime import timedelta

from langchain_core.tools import tool
from sqlalchemy import insert, select, delete
from sqlalchemy.orm import Session

from db import engine
from models import ScheduleDay, User
from models.appointment import Appointment
from models.user import UserRole


@tool
def schedule_appointment(date: int, user_id: int) -> Appointment:
    """
    Schedule an appointment for a specific employee

    :param date: Timestamp of the appointment date
    :param user_id: The user_id of the employee
    :return: Appointment object
    """
    with Session(engine) as session:
        appointment = Appointment(
            date=date,
            user_id=user_id
        )
        session.add(appointment)
        session.commit()
        session.refresh(appointment)
        return appointment

@tool
def get_employee_schedule_days(user_id: int) -> list[ScheduleDay]:
    """
    Get days from employee's schedule

    :param user_id: The user_id of the employee
    :return: list[ScheduleDay]
    """
    with Session(engine) as session:
        schedule_days = list(session.scalars(select(ScheduleDay).filter(ScheduleDay.user_id == user_id)).all())
        return schedule_days

@tool
def get_available_appointment_dates(user_id: int) -> list[str]:
    """
    Get the available appointment dates 30 days from the date after today. Result will be a list of ISO Dates

    :param user_id: The user_id of the employee
    :return: list[str]
    """
    with Session(engine) as session:
        schedule_days = session.scalars(select(ScheduleDay).filter(ScheduleDay.user_id == user_id)).all()
        appointments = session.scalars(select(Appointment).filter(Appointment.user_id == user_id)).all()

        booked_timestamps = {a.date for a in appointments}

    available_dates: list[str] = []
    for i in range(30):
        current_day = (datetime.datetime.now() + timedelta(days=i + 1)).replace(hour=0, minute=0, second=0, microsecond=0)
        day_of_week = current_day.weekday() + 1
        schedule_day = next((day for day in schedule_days if day.day_of_week == day_of_week), None)

        if not schedule_day:
            continue

        for j in range(schedule_day.end_hour - schedule_day.start_hour):
            hour = schedule_day.start_hour + j
            appointment_date = current_day.replace(hour=hour)

            if appointment_date.timestamp() not in booked_timestamps:
                available_dates.append(appointment_date.isoformat())

    return available_dates

@tool
def get_all_employees() -> list[User]:
    """
    Get all employees
    :return: list[User]
    """
    with Session(engine) as session:
        return list(session.scalars(select(User).filter(User.role == UserRole.EMPLOYEE)).all())

@tool
def create_schedule_day(user_id: int, day_of_week: int, start_hour: int, end_hour: int) -> ScheduleDay:
    """
    Use to create record in database for employee's schedule day

    :param user_id: The id of the user
    :param day_of_week: 1 - Monday, 7 - Sunday
    :param start_hour: The start of the shift
    :param end_hour: The end of the shift
    :return: Schedule day
    """

    with Session(engine) as session:
        schedule_day = ScheduleDay(day_of_week=day_of_week, start_hour=start_hour, end_hour=end_hour, user_id=user_id)
        session.add(schedule_day)
        session.commit()
        session.refresh(schedule_day)
        return schedule_day

@tool
def remove_schedule_day(schedule_day_id: int):
    """
    Use to remove record in database for employee's schedule day

    :param schedule_day_id: The id of the schedule day record in DB
    :return: Nothing
    """
    with Session(engine) as session:
        schedule_day = session.scalars(select(ScheduleDay).filter(ScheduleDay.id == schedule_day_id)).first()
        if schedule_day:
            session.delete(schedule_day)
            session.commit()

@tool
def get_current_date():
    """
    Use to get the current date in ISO and timestamp formats
    :return: dictionary with "string" and "timestamp" keys
    """
    now = datetime.datetime.now()
    return {
        "string": now.isoformat(),
        "timestamp": now.timestamp()
    }

@tool
def gen_timestamp(iso_date: str):
    """
    Generate timestamp from provided ISO date

    :param iso_date: ISO formatted date string
    :return: timestamp
    """
    return datetime.datetime.fromisoformat(iso_date).timestamp()

chatbot_tools = [
    schedule_appointment,
    get_employee_schedule_days,
    get_available_appointment_dates,
    get_all_employees,
    create_schedule_day,
    remove_schedule_day,
    get_current_date,
    gen_timestamp
]

