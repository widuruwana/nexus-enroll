from shared.entities import Course, ClassListing, Program
from shared.exceptions import NotFoundError
from backend.modules.course import change_request_repository
from backend.modules.course import class_listing_repository
from backend.modules.course import course_repository
from backend.modules.course import program_repository
from backend.modules.course.change_requests import CourseChangeRequest

def create_course(data: dict) -> dict:
    return course_repository.insert_course(data)

def get_course(course_id: int) -> Course:
    course_data = course_repository.fetch_course(course_id)
    if not course_data:
        raise NotFoundError("Course", course_id)
    listings = class_listing_repository.fetch_class_listings_for_course(course_id)
    return Course(**course_data, class_listings = listings)

def update_course(course_id: int, data: dict) -> dict:
    if not course_repository.fetch_course(course_id):
        raise NotFoundError("Course", course_id)
    return course_repository.update_course(course_id, data)

def delete_course(course_id: int) -> None:
    if not course_repository.fetch_course(course_id):
        raise NotFoundError("Course", course_id)
    course_repository.delete_course(course_id)

def search_courses(department = None, course_number = None, keyword = None, instructor_id = None, semester = None) -> list:
    filters = {
        "department": department,
        "course_number": course_number,
        "keyword": keyword,
        "instructor_id": instructor_id,
        "semester": semester
    }
    courses_raw = course_repository.fetch_all_courses(filters)
    results = []
    for c in courses_raw:
        listings = class_listing_repository.fetch_class_listings_for_course(c["id"])
        c["class_listings"] = listings
        results.append(c)
    return results

def create_class_listing(data: dict) -> dict:
    return class_listing_repository.insert_class_listing(data)

def get_class_listing(class_listing_id: int) -> ClassListing:
    listing_data = class_listing_repository.fetch_class_listing(class_listing_id)
    if not listing_data:
        raise NotFoundError("ClassListing", class_listing_id)
    return ClassListing(**listing_data)

def update_class_listing(class_listing_id: int, data: dict) -> dict:
    if not class_listing_repository.fetch_class_listing(class_listing_id):
        raise NotFoundError("ClassListing", class_listing_id)
    return class_listing_repository.update_class_listing(class_listing_id, data)

def delete_class_listing(class_listing_id: int) -> None:
    if not class_listing_repository.fetch_class_listing(class_listing_id):
        raise NotFoundError("ClassListing", class_listing_id)
    class_listing_repository.delete_class_listing(class_listing_id)

def create_program(data: dict) -> dict:
    return program_repository.insert_program(data)

def get_program(program_id: int) -> dict:
    prog = program_repository.fetch_program(program_id)
    if not prog:
        raise NotFoundError("Program", program_id)
    return prog

def get_program_required_course_ids(program_id: int) -> list[int]:
    prog = get_program(program_id)
    return prog.get("required_course_ids", [])

def update_program(program_id: int, data: dict) -> dict:
    if not program_repository.fetch_program(program_id):
        raise NotFoundError("Program", program_id)
    return program_repository.update_program(program_id, data)

def list_programs() -> list:
    return program_repository.fetch_all_programs()

def submit_change_request(faculty_id: int, class_listing_id: int, change_type: str, details: str) -> dict:
    data = {
        "faculty_id": faculty_id,
        "class_listing_id": class_listing_id,
        "change_type": change_type,
        "details": details
    }
    return change_request_repository.insert_change_request(data)

def approve_change_request(request_id: int) -> dict:
    req_data = change_request_repository.fetch_change_request(request_id)
    if not req_data:
        raise NotFoundError("CourseChangeRequest", request_id)
    
    request_obj = CourseChangeRequest(**req_data)
    request_obj.approve()
    
    change_request_repository.update_change_request_status(request_id, request_obj.status, request_obj.approved_at)
    return change_request_repository.fetch_change_request(request_id)