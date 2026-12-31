PRAGMA foreign_keys = ON;
CREATE TABLE departments (
    department_id INTEGER PRIMARY KEY,
    department_name TEXT NOT NULL UNIQUE
);
CREATE TABLE employees (
    employee_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    department_id INTEGER NOT NULL REFERENCES departments(department_id),
    hire_date TEXT NOT NULL,
    employment_type TEXT NOT NULL CHECK(employment_type IN ('Permanent','Fixed-term')),
    probation_status TEXT NOT NULL CHECK(probation_status IN ('In probation','Completed')),
    distance_from_office_miles INTEGER NOT NULL CHECK(distance_from_office_miles >= 0)
);
-- Each record represents ONE leave day, not a date range.
CREATE TABLE leave_records (
    leave_id INTEGER PRIMARY KEY,
    employee_id INTEGER NOT NULL REFERENCES employees(employee_id),
    leave_date TEXT NOT NULL,
    leave_type TEXT NOT NULL CHECK(leave_type IN ('Sick','Annual')),
    status TEXT NOT NULL CHECK(status IN ('Taken','Requested','Cancelled')),
    UNIQUE(employee_id, leave_date)
);
CREATE TABLE expenses (
    expense_id INTEGER PRIMARY KEY,
    employee_id INTEGER NOT NULL REFERENCES employees(employee_id),
    expense_date TEXT NOT NULL,
    category TEXT NOT NULL CHECK(category IN ('Hotel','Meals','Travel')),
    city TEXT NOT NULL,
    amount_pence INTEGER NOT NULL CHECK(amount_pence >= 0),
    status TEXT NOT NULL CHECK(status IN ('Approved','Pending','Rejected'))
);
CREATE TABLE training_records (
    training_id INTEGER PRIMARY KEY,
    employee_id INTEGER NOT NULL REFERENCES employees(employee_id),
    training_date TEXT NOT NULL,
    course_name TEXT NOT NULL,
    cost_pence INTEGER NOT NULL CHECK(cost_pence >= 0),
    exam_attempt INTEGER NOT NULL CHECK(exam_attempt > 0),
    result TEXT NOT NULL CHECK(result IN ('Pass','Fail','Pending'))
);
CREATE INDEX idx_employees_department ON employees(department_id);
CREATE INDEX idx_leave_employee_date ON leave_records(employee_id,leave_date);
CREATE INDEX idx_expenses_employee_date ON expenses(employee_id,expense_date);
CREATE INDEX idx_training_employee_date ON training_records(employee_id,training_date);
