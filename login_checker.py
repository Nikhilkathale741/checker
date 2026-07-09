import pandas as pd
from playwright.sync_api import sync_playwright
import time

# ==========================
# CONFIGURATION
# ==========================

GRAFANA_URL = "https://stats.exchange1.com/login"

INPUT_FILE = "users.xlsx"
OUTPUT_FILE = "login_results.xlsx"

# ==========================

users = pd.read_excel(INPUT_FILE, engine="openpyxl")

results = []

with sync_playwright() as p:

    browser = p.chromium.launch(headless=False)

    total = len(users)

    print("=" * 50)
    print("Grafana Login Checker Started")
    print("=" * 50)

    for index, row in users.iterrows():

        username = str(row["Username"]).strip()
        password = str(row["Password"]).strip()

        print(f"[{index+1}/{total}] Checking {username} ... ", end="")

        context = browser.new_context()
        page = context.new_page()

        status = "FAILED"
        remarks = ""

        try:

            page.goto(GRAFANA_URL, timeout=30000)

            page.fill('input[name="user"]', username)
            page.fill('input[name="password"]', password)

            page.click('button[type="submit"]')

            page.wait_for_timeout(3000)

            # ---------------------------------
            # LOGIN SUCCESS CHECK
            # ---------------------------------

            if "login" not in page.url.lower():

                status = "SUCCESS"
                remarks = "Login Successful"

                # ---------------------------------
                # LOGOUT
                # ---------------------------------

                try:

                    # Click avatar/profile (bottom left in Grafana)

                    page.locator("button[aria-label*='profile']").click(timeout=3000)

                except:

                    try:
                        page.locator("[data-testid='sidemenu-user-avatar']").click(timeout=3000)
                    except:
                        pass

                page.wait_for_timeout(1000)

                try:
                    page.get_by_text("Sign out").click(timeout=3000)
                except:
                    pass

                remarks = "Login & Logout Successful"

                print("SUCCESS")

            else:

                status = "FAILED"
                remarks = "Invalid Username or Password"

                print("FAILED")

        except Exception as e:

            status = "ERROR"
            remarks = str(e)

            print("ERROR")

        results.append({
            "Username": username,
            "Status": status,
            "Remarks": remarks
        })

        context.close()

    browser.close()

# ==========================
# SAVE RESULT
# ==========================

result_df = pd.DataFrame(results)

result_df.to_excel(OUTPUT_FILE, index=False)

print("\n" + "=" * 50)
print("Completed")
print("=" * 50)

print(f"Passed : {len(result_df[result_df['Status']=='SUCCESS'])}")
print(f"Failed : {len(result_df[result_df['Status']!='SUCCESS'])}")

print(f"\nReport Saved : {OUTPUT_FILE}")