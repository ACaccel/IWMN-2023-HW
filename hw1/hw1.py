import matplotlib.pyplot as plt
import numpy as np

# unit conversion functions
def CtoK(x):
    return x + 273.15
def dBtoW(x):
    return pow(10, x/10)
def dBmtoW(x):
    return pow(10, x/10) / 1000
def WtodB(x):
    return 10 * np.log10(x)

# Given conditions
T = 27      # Celsius
B = 10e6    # MHz
Pt = 33     # dBm
Gt = 14     # dB
Gr = 14     # dB
ht = 51.5   # m, height of the building + the base station
hr = 1.5    # m, height of the mobile device
# 100 linearly spaced numbers
d = np.linspace(1,1000,1000)
# g(d) function
g = pow((ht*hr), 2) / pow(d, 4)

# unit conversion
T = CtoK(T)
Pt = dBmtoW(Pt)
Gt = dBtoW(Gt)
Gr = dBtoW(Gr)

fig = plt.figure(figsize=(10, 8))
#-------------Problem 1.1---------------#
# function
PrW = g * Pt * Gt * Gr
Pr = WtodB(PrW)

# plot figure
plt.subplot(2, 2, 1)
plt.plot(d, Pr)
plt.title('P1.1 Received Power vs Distance')
plt.xlabel('Distance (m)')
plt.ylabel('Received Power (dB)')
#-------------Problem 1.2---------------#
# SINR
N = 1.38e-23 * T * B
SINR = WtodB(PrW/N)

# plot figure
plt.subplot(2, 2, 2)
plt.plot(d, SINR)
plt.title('P1.2 SINR vs Distance')
plt.xlabel('Distance (m)')
plt.ylabel('SINR (dB)')

#-------------Problem 2.1---------------#
sigma = 6   # dB

shadow = pow(10, np.random.normal(0, dBtoW(sigma), size=len(d)) / 10)
PrW = shadow * g * Pt * Gt * Gr
Pr = WtodB(PrW)

# plot figure
plt.subplot(2, 2, 3)
plt.plot(d, Pr)
plt.title('P2.1 Received Power vs Distance')
plt.xlabel('Distance (m)')
plt.ylabel('Received Power (dB)')
#-------------Problem 2.2---------------#
N = 1.38e-23 * T * B
SINR = WtodB(PrW/N)

# plot figure
plt.subplot(2, 2, 4)
plt.plot(d, SINR)
plt.title('P2.2 SINR vs Distance')
plt.xlabel('Distance (m)')
plt.ylabel('SINR (dB)')
#---------------------------------------#

plt.show()