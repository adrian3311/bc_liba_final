import matplotlib.pyplot as plt

# Jednoduche demo data pre porovnanie predpovede a reality.
time = [1, 2, 3, 4, 5]
forecast = [10, 12, 14, 13, 15]
real = [9, 11, 13, 12, 14]

# Dve serie v jednom grafe.
plt.plot(time, forecast, label="Predpoveď")
plt.plot(time, real, label="Realita")

plt.xlabel("čas")
plt.ylabel("teplota (°C)")
plt.legend()
plt.title("Porovnanie predpovede a reality")

plt.show()