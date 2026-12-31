-- Q1: employees per department
SELECT d.department_name, COUNT(e.employee_id) AS employee_count
FROM departments d LEFT JOIN employees e USING(department_id)
GROUP BY d.department_id ORDER BY d.department_name;

-- Q2: IT employees
SELECT COUNT(*) AS it_employee_count
FROM employees e JOIN departments d USING(department_id)
WHERE d.department_name='IT';

-- Q3: employees currently in probation
SELECT name, hire_date FROM employees WHERE probation_status='In probation' ORDER BY name;

-- Q4: sick leave days taken by employee in the demo rolling year
SELECT e.name, COUNT(l.leave_id) AS sick_days
FROM employees e JOIN leave_records l USING(employee_id)
WHERE l.leave_type='Sick' AND l.status='Taken'
AND l.leave_date > date('2027-12-31','-12 months')
AND l.leave_date <= '2027-12-31'
GROUP BY e.employee_id ORDER BY sick_days DESC,e.name;

-- Q5: approved expenses by department (GBP)
SELECT d.department_name, ROUND(SUM(x.amount_pence)/100.0,2) AS total_gbp
FROM expenses x JOIN employees e USING(employee_id) JOIN departments d USING(department_id)
WHERE x.status='Approved' GROUP BY d.department_id ORDER BY total_gbp DESC;

-- Q6: failed training exams
SELECT e.name,t.course_name,t.exam_attempt
FROM training_records t JOIN employees e USING(employee_id) WHERE t.result='Fail';

-- Q7: hybrid example, after retrieving 10-day policy threshold (POL-008)
-- Illustrative screening, not payroll entitlement: no historical probation dates/pay history.
SELECT e.name,COUNT(l.leave_id) AS sick_days,COUNT(l.leave_id)-10 AS excess_days
FROM employees e JOIN leave_records l USING(employee_id)
WHERE e.employment_type='Permanent' AND e.probation_status='Completed'
AND l.leave_type='Sick' AND l.status='Taken'
AND l.leave_date > date('2027-12-31','-12 months')
AND l.leave_date <= '2027-12-31'
GROUP BY e.employee_id HAVING COUNT(l.leave_id)>10 ORDER BY e.name;

-- Q8: hybrid example, after retrieving >60-mile distance rule (POL-001)
-- Potential remote-attendance exception candidates; actual remote status is not stored.
SELECT name,distance_from_office_miles FROM employees WHERE distance_from_office_miles>60
ORDER BY distance_from_office_miles DESC,name;
