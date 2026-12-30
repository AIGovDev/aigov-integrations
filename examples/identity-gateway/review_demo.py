"""Local reviewer client. Display the exact synthetic action in the trusted UI first."""
import json
import os
from urllib.request import Request, urlopen

reference = input("Reference: ").strip()
print("Review the synthetic action printed by the trusted host before approving.")
if input("Type APPROVE to record approval, anything else to reject: ") != "APPROVE":
    approve = False
else:
    approve = True
data = json.dumps({"reference": reference, "approve": approve}).encode()
req = Request("http://127.0.0.1:18765/review", data=data, method="POST",
              headers={"Content-Type": "application/json",
                       "Authorization": "Bearer " + os.environ["REVIEWER_ACCESS_TOKEN"],
                       "X-AIGov-Bridge-Key": os.environ["AIGOV_BRIDGE_KEY"]})
with urlopen(req, timeout=10) as response:
    print(response.read().decode())
