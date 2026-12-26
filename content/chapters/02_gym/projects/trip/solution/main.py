minutes = int(input("Minutes: "))
kilometres = float(input("Kilometres: "))
print(f"{minutes // 60} h {minutes % 60} min")
print(f"{kilometres / (minutes / 60):.1f} km/h")
