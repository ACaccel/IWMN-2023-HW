import matplotlib.pyplot as plt
import numpy as np
import shapely.geometry as shape

# unit conversion functions
def CtoK(x):
    return x + 273.15
def dBtoW(x):
    return pow(10, x/10)
def dBmtoW(x):
    return pow(10, x/10) / 1000
def WtodB(x):
    return 10 * np.log10(x)

# Constants
T = 27      # Celsius
BW = 10e6   # MHz
Pb = 23     # dBm, power of base stations
Pm = 0      # dBm, power of mobile stations
Gt = 0      # dB
Gr = 0      # dB
ht = 51.5   # m, height of the building + the base station
hr = 1.5    # m, height of the mobile device
isd = 500   # m, Inter-site distance
num_devices = 150
central_base_station_coord = (0, 0)
np.random.seed(42)  # Set seed for reproducibility

# unit conversion
T = CtoK(T)
Pb = dBmtoW(Pb)
Pm = dBmtoW(Pm)
Gt = dBtoW(Gt)
Gr = dBtoW(Gr)

# g(d) function
def twoRayGround(ht, hr, d):
    return pow((ht*hr), 2) / pow(d, 4)

# generate cell
def generate_cell(x, y):
    return shape.Polygon([[x-(500/np.sqrt(3)), y+0], [x-(250/np.sqrt(3)), y+250], [x+(250/np.sqrt(3)), y+250], 
                          [x+(500/np.sqrt(3)), y+0], [x+(250/np.sqrt(3)), y-250], [x-(250/np.sqrt(3)), y-250],
                          [x-(500/np.sqrt(3)), y+0]])

# compute distance
def distance(a, b):
    return np.sqrt(pow(a[0] - b[0], 2) + pow(a[1] - b[1], 2))

#--------------------Problem 1--------------------#
plt.figure(figsize=(10, 10))

# Plot the central base station
base_station_x, base_station_y = central_base_station_coord
plt.scatter(base_station_x, base_station_y, color='blue', label='Base Station')

# Plot the base stations surrounding the central base station
for i in range(6):
    angle = i * 60 + 30  # Angle between base stations
    base_station_x = central_base_station_coord[0] + isd * np.cos(np.radians(angle))
    base_station_y = central_base_station_coord[1] + isd * np.sin(np.radians(angle))
    plt.scatter(base_station_x, base_station_y, color='blue')
    
    # draw hexagon
    cell = generate_cell(base_station_x, base_station_y)
    px, py = cell.exterior.xy
    plt.plot(px, py, color='blue')

# Generate random positions for mobile devices
transmitter_coords = []
receiver_coords = []
for i in range(num_devices // 2):
    radius = np.random.uniform(0, 250)
    angle = np.random.uniform(0, 2 * np.pi)
    transmitter_x = radius * np.cos(angle)
    transmitter_y = radius * np.sin(angle)
    dis = np.random.uniform(20, 200)
    receiver_x = transmitter_x - dis * np.cos(angle)
    receiver_y = transmitter_y - dis * np.sin(angle)
    transmitter_coords.append((transmitter_x, transmitter_y))
    receiver_coords.append((receiver_x, receiver_y))

    plt.scatter(transmitter_x, transmitter_y, color='red', label='D2D Transmitter' if i == 0 else None, s=5)
    plt.scatter(receiver_x, receiver_y, color='green', label='D2D Receiver' if i == 0 else None, s=5)

# Set axis labels and legend
plt.xlabel('X Coordinate')
plt.ylabel('Y Coordinate')
plt.legend()
plt.title('1. Topology Diagram')
plt.show()

#--------------------Problem 2--------------------#

uplink_SINR = []
downlink_SINR = []
noise = 1.38e-23 * T * BW

# Perform simulations
for i in range(len(transmitter_coords)):
    # Received power
    d_tx_bs = distance(transmitter_coords[i], central_base_station_coord)
    d_rx_bs = distance(receiver_coords[i], central_base_station_coord)
    ms_power = twoRayGround(ht, hr, d_tx_bs) * Pm * Gt * Gr
    bs_power = twoRayGround(ht, hr, d_rx_bs) * Pb * Gt * Gr

    # Uplink SINR
    uplink_SINR.append(WtodB(ms_power / noise))

    # Downlink SINR
    Q = np.sqrt(3) * ((isd/np.sqrt(3)) / d_rx_bs) # Q = D/r * r/d
    CCI = 1 / (2 * (pow(Q-1, -4) + pow(Q, -4) + pow(Q+1, -4)))
    I = bs_power / CCI
    downlink_SINR.append(WtodB(bs_power / (noise + I)))
    
# Plotting CDF of uplink SINR
plt.figure()
plt.hist(uplink_SINR, bins=100, density=True, cumulative=True, histtype='step', linewidth=1.5)
plt.xlabel('Uplink SINR (dB)')
plt.ylabel('CDF')
plt.title('2.(1) Uplink SINR CDF')
plt.grid(True)

# Plotting CDF of downlink SINR
plt.figure()
plt.hist(downlink_SINR, bins=100, density=True, cumulative=True, histtype='step', linewidth=1.5)
plt.xlabel('Downlink SINR (dB)')
plt.ylabel('CDF')
plt.title('2.(2) Downlink SINR CDF')
plt.grid(True)
plt.show()

#--------------------Problem 3--------------------#

DL_throughput = []

# Shannon Capacity
for sinr in downlink_SINR:
    DL_throughput.append(BW * np.log2(1 + dBtoW(sinr)))

# Print average downlink throughput
average_throughput = np.mean(DL_throughput)
print("Average Downlink Throughput: {:.2f} Mbps".format(average_throughput / 1e6))

#--------------------Problem 4--------------------#

d2d_SINR = []

# Perform simulations
for i in range(len(transmitter_coords)):
    # Received power
    d_tx_rx = distance(transmitter_coords[i], receiver_coords[i])
    ms_power = twoRayGround(ht, hr, d_tx_rx) * Pm * Gt * Gr

    # Interference
    denominator = 0
    for j in range(len(transmitter_coords)):
        if j != i:
            denominator += pow(distance(transmitter_coords[i], transmitter_coords[j]), -4)
    CCI = pow(d_tx_rx, -4) / denominator
    I = ms_power / CCI
    
    # D2D SINR
    d2d_SINR.append(WtodB(ms_power / (noise + I)))

# Plotting CDF of D2D SINR
plt.figure()
plt.hist(d2d_SINR, bins=100, density=True, cumulative=True, histtype='step', linewidth=1.5)
plt.xlabel('D2D SINR (dB)')
plt.ylabel('CDF')
plt.title('4. D2D SINR CDF')
plt.grid(True)
plt.show()

#--------------------Problem 5--------------------#

d2d_throughput = []

# Shannon Capacity
for sinr in d2d_SINR:
    d2d_throughput.append(BW * np.log2(1 + dBtoW(sinr)))

# Print average D2D throughput
average_throughput = np.mean(d2d_throughput)
print("Average D2D Throughput: {:.2f} Mbps".format(average_throughput / 1e6))

#--------------------Problem 6--------------------#

# Varying number of D2D pairs
num_d2d_pairs = np.arange(2, 150, 1)
system_throughput = []

for num_pairs in num_d2d_pairs:
    tx_coords = []
    rx_coords = []
    # Generate random positions for additional D2D pairs
    for i in range(num_pairs):
        radius = np.random.uniform(0, 250)
        angle = np.random.uniform(0, 2 * np.pi)
        transmitter_x = radius * np.cos(angle)
        transmitter_y = radius * np.sin(angle)
        dis = np.random.uniform(20, 200)
        receiver_x = transmitter_x - dis * np.cos(angle)
        receiver_y = transmitter_y - dis * np.sin(angle)
        tx_coords.append((transmitter_x, transmitter_y))
        rx_coords.append((receiver_x, receiver_y))

    # Calculate system throughput
    d2d_SINR = []
    for i in range(len(tx_coords)):
        # Received power
        d_tx_rx = distance(tx_coords[i], rx_coords[i])
        ms_power = twoRayGround(ht, hr, d_tx_rx) * Pm * Gt * Gr

        # Interference
        denominator = 0
        for j in range(len(tx_coords)):
            if j != i:
                denominator += pow(distance(tx_coords[i], tx_coords[j]), -4)
        CCI = pow(d_tx_rx, -4) / denominator
        I = ms_power / CCI

        # D2D SINR
        d2d_SINR.append(WtodB(ms_power / (noise + I)))

    # Shannon Capacity and system throughput
    d2d_throughput = []
    for sinr in d2d_SINR:
        d2d_throughput.append(BW * np.log2(1 + dBtoW(sinr)))

    system_throughput.append(np.mean(d2d_throughput) / 1e6)

# Plotting the system throughput vs. number of D2D pairs
plt.figure()
plt.plot(num_d2d_pairs, system_throughput, linestyle='-', color='blue')
plt.xlabel('Number of D2D Pairs')
plt.ylabel('System Throughput (Mbps)')
plt.title('6. System Throughput vs. Number of D2D Pairs')
plt.grid(True)
plt.show()