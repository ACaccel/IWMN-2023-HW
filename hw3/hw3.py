import numpy as np
import matplotlib.pyplot as plt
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

# Given conditions
T = 27      # Celsius
BW = 10e6   # MHz
Pb = 33     # dBm, power of base stations
Pm = 23     # dBm, power of mobile stations
Gt = 14     # dB
Gr = 14     # dB
ht = 51.5   # m, height of the building + the base station
hr = 1.5    # m, height of the mobile device
ISD = 500   # m, inter site distance

# unit conversion
T = CtoK(T)
Pb = dBmtoW(Pb)
Pm = dBmtoW(Pm)
Gt = dBtoW(Gt)
Gr = dBtoW(Gr)

#-------------Problem 1---------------#
fig1, ax = plt.subplots()
fig1.set_figheight(8)
fig1.set_figwidth(10)

center = [[0, 0], [0, 500], [250*np.sqrt(3), 250], [250*np.sqrt(3), -250], [0, -500],
               [-250*np.sqrt(3), -250], [-250*np.sqrt(3), 250], [0, 1000], [250*np.sqrt(3), 750],
               [500*np.sqrt(3), 500], [500*np.sqrt(3), 0], [500*np.sqrt(3), -500],
               [250*np.sqrt(3), -750], [0, -1000], [-250*np.sqrt(3), -750], [-500*np.sqrt(3), -500],
               [-500*np.sqrt(3), 0], [-500*np.sqrt(3), 500], [-250*np.sqrt(3), 750]]
all_cells = []

# plot points
for i in range(19):
    cell = generate_cell(center[i][0], center[i][1])
    all_cells.append(cell)
    px, py = cell.exterior.xy
    ax.plot(px, py, color='red')
    ax.text(center[i][0], center[i][1], f'{i+1}')

ax.set_title('Problem 1: Cell IDs arrangement')
ax.set_xlabel('Distance (m)')
ax.set_ylabel('Distance (m)')
plt.show()

#-------------Problem 2---------------#
# parameter
initPos = [250, 0]
minSpeed = 1    # m/s
maxSpeed = 15   # m/s
minT = 1        # second
maxT = 6        # second
stime = 900     # second
# set random seed for being able to be reproduced
np.random.seed(1)

def deviceMove(x, y, t):
    direction = np.random.uniform(0, 2*np.pi)
    velocity = np.random.uniform(minSpeed, maxSpeed)
    time = np.random.uniform(minT, maxT)

    vx = np.cos(direction) * velocity
    vy = np.sin(direction) * velocity
    return [vx, vy, time]

# simulation
handoff_record = []
handoff_count = 0
curCellID = 1
curCell = generate_cell(0, 0)
x = initPos[0]
y = initPos[1]
curtime = 0
recordx = []
recordy = []
print('Simulating for problem 2 ...')
while curtime < stime:
    res = deviceMove(x, y, curtime)
    pos = shape.Point(x + res[0] * res[2], y + res[1] * res[2])
    if not curCell.contains(pos):
        # simulation of handoff
        sim_endtime = curtime + res[2]
        tick = 0.001    # milisecond
        while (curtime < sim_endtime):
            x = x + res[1] * tick
            y = y + res[2] * tick
            curtime = curtime + tick
            simPos = shape.Point(x, y)
            if not curCell.contains(simPos):
                # find handoff destination
                for i in range(19):
                    cell = generate_cell(center[i][0], center[i][1])
                    if cell.contains(simPos):
                        handoff_count = handoff_count + 1
                        handoff_record.append([f'{round(curtime, 3)}', f'{curCellID}', f'{i + 1}'])
                        curCellID = i + 1
                        curCell = cell
                        break
                break
    else:
        x = x + res[0] * res[2]
        y = y + res[1] * res[2]
        curtime = curtime + res[2]
    
    recordx.append(x)
    recordy.append(y)

# visualization of the device move
fig2, ax2 = plt.subplots()
fig2.set_figheight(8)
fig2.set_figwidth(10)
for i in range(19):
    cell = generate_cell(center[i][0], center[i][1])
    all_cells.append(cell)
    px, py = cell.exterior.xy
    ax2.plot(px, py, color='red')
    ax2.text(center[i][0], center[i][1], f'{i+1}')

ax2.set_title('Problem 1: Cell IDs arrangement')
ax2.set_xlabel('Distance (m)')
ax2.set_ylabel('Distance (m)')
ax2.scatter(recordx, recordy, s=5)
plt.show()

# output handoff event list
columns=["Time (s)", "Source cell ID", "Destination cell ID"]
plt.axis('off')
plt.title('Problem 2: handoff event (coordination-based)')
plt.table(cellText=handoff_record, colLabels=columns, loc="center")
plt.show()

#-------------Problem 3---------------#
print('Problem 3: How many handoff events happen during the total simulation time?')
print(f'Answer: {handoff_count}')

#-------------------------------------#