import os

print("EV BATTERY INTELLIGENCE - PROJECT FILES")
print("-" * 50)

for file in os.listdir("."):
    if os.path.isfile(file):
        size = os.path.getsize(file) / 1024

        print(f"{file:<45} {size:.2f} KB")