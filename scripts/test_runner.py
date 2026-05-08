#!/usr/bin/env python3
"""完整测试脚本：启动后端并验证所有接口和页面"""
import subprocess
import time
import sys
import os

BACKEND_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

def run_tests():
    import requests

    proc = subprocess.Popen(
        [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "run.py"),
         "--host", "0.0.0.0", "--port", "8000", "--no-reload"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    print(f"[1/10] 后端启动 PID: {proc.pid}")
    time.sleep(4)

    passed = 0
    failed = 0

    def test(name, method, url, expect_code=200, check_fn=None):
        nonlocal passed, failed
        try:
            r = method(url, timeout=5)
            ok = r.status_code == expect_code
            extra = ""
            if ok and check_fn:
                ok = check_fn(r)
            if ok:
                print(f"  [{passed+failed+1}/10] PASS {name}: {r.status_code}")
                passed += 1
            else:
                print(f"  [{passed+failed+1}/10] FAIL {name}: status={r.status_code}, check failed")
                failed += 1
        except Exception as e:
            print(f"  [{passed+failed+1}/10] FAIL {name}: {e}")
            failed += 1

    test("Health Check", requests.get, "http://localhost:8000/health")
    test("V1 Overview", requests.get, "http://localhost:8000/api/v1/analysis/overview",
         check_fn=lambda r: "total_jobs" in r.json().get("data", {}))
    test("V1 City Salary", requests.get, "http://localhost:8000/api/v1/analysis/city-salary?limit=5",
         check_fn=lambda r: isinstance(r.json().get("data", {}).get("cities"), list))
    test("V1 Tech Trends", requests.get, "http://localhost:8000/api/v1/analysis/tech-trends?limit=5",
         check_fn=lambda r: isinstance(r.json().get("data", {}).get("keywords"), list))
    test("V1 Jobs List", requests.get, "http://localhost:8000/api/v1/data/jobs?page_size=3",
         check_fn=lambda r: "jobs" in r.json().get("data", {}))
    test("V2 Map Heatmap", requests.get, "http://localhost:8000/api/v2/map/heatmap",
         check_fn=lambda r: r.status_code in [200, 500])  # may fail if no data
    test("V3 Analytics Overview", requests.get, "http://localhost:8000/api/v3/analytics/overview",
         check_fn=lambda r: "city_count" in r.json().get("data", {}))
    test("V3 City Analytics", requests.get, "http://localhost:8000/api/v3/analytics/cities?limit=3",
         check_fn=lambda r: len(r.json().get("data", {}).get("cities", [])) > 0)
    test("V3 Salary Analytics", requests.get, "http://localhost:8000/api/v3/analytics/salary",
         check_fn=lambda r: "distribution" in r.json().get("data", {}))
    test("V3 Filters", requests.get, "http://localhost:8000/api/v3/analytics/filters",
         check_fn=lambda r: "cities" in r.json().get("data", {}))

    # Frontend page check
    try:
        r = requests.get("http://localhost:8000/", timeout=5)
        html = r.text
        has_title = "IT岗位招聘" in html
        has_root = 'id="root"' in html
        has_script = "assets/index-" in html
        print(f"  [11] Frontend Page: status={r.status_code}, title={has_title}, root={has_root}, script={has_script}")
        if has_title and has_root:
            passed += 1
        else:
            failed += 1
    except Exception as e:
        print(f"  [11] Frontend Page FAIL: {e}")
        failed += 1

    print("\n" + "=" * 50)
    print(f"  测试结果: {passed} 通过, {failed} 失败")
    print("=" * 50)

    proc.terminate()
    try:
        proc.wait(timeout=5)
    except:
        proc.kill()

    return failed == 0

if __name__ == "__main__":
    ok = run_tests()
    sys.exit(0 if ok else 1)
