import matplotlib.pyplot as plt
import simpy
from collections import Counter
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
def WtodBm(x):
    return 10 * np.log10(x * 1000)

# Constants
T = 27      # Celsius
BW = 10e6   # MHz
Pd = 23     # dBm, power of device
Gt = 0      # dB
Gr = 0      # dB
hd = 1.5    # m, height of the device

dv = 50     # m, distance between vehicles
num_lanes = 3    # number of lanes
highway_length = 1000   # m
lane_width = 3  # m
cars_per_lane = highway_length // dv

tx_period = 100 # ms, transmission period
simulation_time = 900 # s, simulation time
np.random.seed(0)  # Set seed for reproducibility

# unit conversion
T = CtoK(T)
Pd = dBmtoW(Pd)
Gt = dBtoW(Gt)
Gr = dBtoW(Gr)

# g(d) function
def twoRayGround(ht, hr, d):
    return pow((ht*hr), 2) / pow(d, 4)

# compute distance
def distance(a, b):
    return np.sqrt(pow(a[0] - b[0], 2) + pow(a[1] - b[1], 2))

#--------------------Problem 1--------------------#

fig, ax = plt.subplots()
car_coords = [[], [], []]

# Plotting the lanes
for i in range(num_lanes):
    lane_y = i * lane_width
    ax.plot([0, highway_length], [lane_y, lane_y], color='black', linewidth=1)
    ax.plot([0, highway_length], [lane_y+3, lane_y+3], color='black', linewidth=1)

    # Plotting the cars in each lane
    for j in range(highway_length // dv):
        car_coords[i].append((j * dv + i*25, lane_y + lane_width / 2))
        ax.scatter(car_coords[i][j][0], car_coords[i][j][1], color='red', s=50)

# Setting the plot limits and aspect ratio
ax.set_xlim(0, highway_length)
ax.set_aspect(aspect=10)

# Labeling the lanes
for i in range(num_lanes):
    lane_y = i * lane_width + lane_width / 2
    ax.text(-50, lane_y, 'Lane {}'.format(i+1), ha='right', va='center')

# Removing ticks and spines
# ax.set_xticks([])
# ax.set_yticks([])
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['bottom'].set_visible(False)
ax.spines['left'].set_visible(False)

# Displaying the figure
plt.show()

#--------------------Problem 2--------------------#

# Selecting the observation device
observation_lane = num_lanes // 2
observation_device = cars_per_lane // 2
observation_coords = car_coords[observation_lane][observation_device]

# Calculate the received power at the observation device
received_powers = []
distances = []
for i in range(num_lanes):
    for j in range(cars_per_lane):
        if not (i == observation_lane and j == observation_device):
            device_coords = car_coords[i][j]
            d = distance(observation_coords, device_coords)
            power = twoRayGround(hd, hd, d) * Pd * Gt * Gr
            received_powers.append(WtodBm(power))
            distances.append(d)

# Plotting the figure
fig, ax = plt.subplots()
ax.scatter(distances, received_powers, color='blue', s=5)
ax.set_xlabel('Distance (m)')
ax.set_ylabel('Received Power (dBm)')
ax.set_title('Problem 2, Received Power vs. Distance')
plt.show()

#--------------------Problem 3--------------------#

# Constants
num_devices = num_lanes * cars_per_lane
tx_period = 100  # ms, transmission period
sim_time = 900  # s, simulation time
noise = 1.38e-23 * T * BW
env = simpy.Environment()
SINR = []
distances = []

# Start simulation processes for all devices
def SINR_process():
    while True:
        # Randomly select all devices time to transmit
        randomtime = []
        timeCounter = Counter()
        for i in range(num_devices):
            randomtime.append(np.random.randint(1, tx_period))
            timeCounter[randomtime[i]] += 1
        
        # calculate SINR
        for i in range(num_devices):
            device_coords = car_coords[i // cars_per_lane][i % cars_per_lane]
            if device_coords[0] == observation_coords[0] and device_coords[1] == observation_coords[1]:
                continue
            d = distance(observation_coords, device_coords)
            power = twoRayGround(hd, hd, d) * Pd * Gt * Gr
            I = 0

            # Interference
            if timeCounter[randomtime[i]] > 1:
                denominator = 0
                for j in range(num_devices):
                    if j != i and randomtime[j] == randomtime[i]:
                        cur_coords = car_coords[j // cars_per_lane][j % cars_per_lane]
                        if not (cur_coords[0] == observation_coords[0] and cur_coords[1] == observation_coords[1]):
                            denominator += pow(distance(observation_coords, cur_coords), -4)
                
                if denominator != 0:
                    CCI = pow(d, -4) / denominator
                    I = power / CCI

            distances.append(d)
            SINR.append(power / (noise + I))
        yield env.timeout(tx_period / 1000)      

# Run simulation
env.process(SINR_process())
env.run(until=sim_time)

# Calculate average SINR
db_SINR = []
formatted_SINR = []
formatted_distances = []
for i in range(len(SINR)):
    if distances[i] in formatted_distances:
        formatted_SINR[formatted_distances.index(distances[i])].append(SINR[i])
    else:
        formatted_distances.append(distances[i])
        formatted_SINR.append([SINR[i]])

for i in range(len(formatted_SINR)):
    formatted_SINR[i] = np.mean(formatted_SINR[i])
    db_SINR.append(WtodB(formatted_SINR[i]))

# Plotting the figure
fig, ax = plt.subplots()
ax.scatter(formatted_distances, db_SINR, color='blue', s=5)
ax.set_xlabel('Distance (m)')
ax.set_ylabel('Average SINR (dB)')
ax.set_title('Problem 3, Average SINR vs. Distance')
plt.show()

#--------------------Problem 4--------------------#

# Calculate Shannon Capacity
shannon_capacity = []
for i in range(len(formatted_SINR)):
    shannon_capacity.append((BW * np.log2(1 + formatted_SINR[i])) / 1e6)

# Plotting the figure
fig, ax = plt.subplots()
ax.scatter(formatted_distances, shannon_capacity, color='green', s=5)
ax.set_xlabel('Distance (m)')
ax.set_ylabel('Shannon Capacity (Mbps)')
ax.set_title('Problem 4, Shannon Capacity vs. Distance')
plt.show()

#--------------------Problem 5--------------------#

shannon_capacity_300m = []

for i in range(len(shannon_capacity)):
    if formatted_distances[i] <= 300:
        shannon_capacity_300m.append(shannon_capacity[i])

min_data_rate = np.mean(shannon_capacity_300m)
packet_size = min_data_rate * tx_period / 1000

print("Proper Packet Size: {} Mbytes".format(packet_size))