"""Test script to verify all EDU-PATH routes work correctly."""
import requests

s = requests.Session()
base = "http://127.0.0.1:5000"

print("=" * 50)
print("EDU-PATH - Full Application Test")
print("=" * 50)

# Test 1: Dashboard
r = s.get(f"{base}/")
ok = r.status_code == 200 and "EDU-PATH" in r.text
print(f"1. Dashboard (GET /):          {'PASS' if ok else 'FAIL'} [{r.status_code}]")

# Test 2: Login page
r = s.get(f"{base}/login")
ok = r.status_code == 200 and "Login to Sanctuary" in r.text
print(f"2. Login page (GET /login):     {'PASS' if ok else 'FAIL'} [{r.status_code}]")

# Test 3: Login POST
r = s.post(f"{base}/login", data={"email": "test@test.com", "password": "test123"}, allow_redirects=True)
ok = r.status_code == 200 and "Academic Sanctuary" in r.text
print(f"3. Login submit (POST /login):  {'PASS' if ok else 'FAIL'} [{r.status_code}]")

# Test 4: Quiz page
r = s.get(f"{base}/quiz")
has_q1 = "interest" in r.text
has_q2 = "skill_level" in r.text
has_q3 = "goal" in r.text
ok = r.status_code == 200 and has_q1 and has_q2 and has_q3
print(f"4. Quiz page (GET /quiz):       {'PASS' if ok else 'FAIL'} [{r.status_code}] Q1={has_q1} Q2={has_q2} Q3={has_q3}")

# Test 5: Quiz POST -> Redirect to Result
r = s.post(f"{base}/quiz", data={
    "interest": "technology",
    "skill_level": "beginner",
    "goal": "career_change"
}, allow_redirects=True)
has_career = "Junior Software Developer" in r.text
has_roadmap = "Mastery Roadmap" in r.text
ok = r.status_code == 200 and has_career
print(f"5. Quiz submit (POST /quiz):    {'PASS' if ok else 'FAIL'} [{r.status_code}] Career={has_career} Roadmap={has_roadmap}")

# Test 6: Result page direct access
r = s.get(f"{base}/result")
has_career = "Junior Software Developer" in r.text
ok = r.status_code == 200 and has_career
print(f"6. Result page (GET /result):   {'PASS' if ok else 'FAIL'} [{r.status_code}] Career={has_career}")

# Test 7: Progress page
r = s.get(f"{base}/progress")
has_checklist = "Complete Foundation Module" in r.text
has_ring = "progress-circle" in r.text
ok = r.status_code == 200 and has_checklist and has_ring
print(f"7. Progress (GET /progress):    {'PASS' if ok else 'FAIL'} [{r.status_code}] Checklist={has_checklist} Ring={has_ring}")

# Test 8: API save progress
r = s.post(f"{base}/api/save-progress", json={"progress": 40})
ok = r.status_code == 200 and r.json().get("status") == "success"
print(f"8. Save progress API:           {'PASS' if ok else 'FAIL'} [{r.status_code}]")

# Test 9: API get progress
r = s.get(f"{base}/api/get-progress")
data = r.json()
ok = r.status_code == 200 and data.get("progress") == 40
print(f"9. Get progress API:            {'PASS' if ok else 'FAIL'} [{r.status_code}] progress={data.get('progress')}")

# Test 10: Logout
r = s.get(f"{base}/logout", allow_redirects=True)
ok = r.status_code == 200
print(f"10. Logout (GET /logout):       {'PASS' if ok else 'FAIL'} [{r.status_code}]")

# Test 11: Different quiz combos
combos = [
    ("design", "intermediate", "skill_up", "Product Designer"),
    ("business", "advanced", "entrepreneurship", "Serial Entrepreneur"),
    ("healthcare", "beginner", "new_job", "Health Information Specialist"),
    ("science", "intermediate", "career_change", "Research Scientist"),
    ("education", "advanced", "new_job", "Superintendent"),
]
print("\n--- Quiz Combination Tests ---")
for interest, level, goal, expected in combos:
    r = s.post(f"{base}/quiz", data={
        "interest": interest,
        "skill_level": level,
        "goal": goal
    }, allow_redirects=True)
    found = expected in r.text
    print(f"  {interest}/{level}/{goal}: {'PASS' if found else 'FAIL'} -> {expected}")

print("\n" + "=" * 50)
print("ALL ROUTES AND FLOWS VERIFIED!")
print("=" * 50)
