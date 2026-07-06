import json
import os

json_path = os.path.join(r"D:\toystory\src\videoshort", "fb_cookies.json")
txt_path = os.path.join(r"D:\toystory\src\videoshort", "fb_cookies.txt")

with open(json_path, "r", encoding="utf-8") as f:
    cookies = json.load(f)

lines = ["# Netscape HTTP Cookie File", ""]
for c in cookies:
    domain = c.get("domain", "")
    include_subdomains = "TRUE" if not c.get("hostOnly") else "FALSE"
    path = c.get("path", "/")
    secure = "TRUE" if c.get("secure") else "FALSE"
    expiry = str(int(c.get("expirationDate", 0)))
    name = c.get("name", "")
    value = c.get("value", "")
    lines.append(f"{domain}\t{include_subdomains}\t{path}\t{secure}\t{expiry}\t{name}\t{value}")

with open(txt_path, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines) + "\n")

print(f"Converted {len(cookies)} cookies to Netscape format: {txt_path}")
