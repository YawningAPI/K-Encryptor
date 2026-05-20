import subprocess
import base64


# priv_b64 = base64.b64encode(private_bytes).decode()
# pub_b64 = base64.b64encode(public_bytes).decode()
#
# subprocess.run([
#     "security", "add-generic-password",
#     "-a", "k-test-private",
#     "-s", "k-el-private-key",
#     "-w", "1kwey",
#     "-U"   # update if exists
# ], check=True)

#
# subprocess.run([
#     "security", "add-generic-password",
#     "-a", "k-test-public",
#     "-s", "k-el-public-key",
#     "-w", "2kwey",
#     "-U"
# ], check=True)
#
# print("done")
#print

def get_key(service):
    result = subprocess.run(
        ["security", "find-generic-password", "-s", service, "-w"],
        check=True,
        capture_output=True,
        text=True
    )
    return result.stdout.strip()


get_key(
    "security"
)