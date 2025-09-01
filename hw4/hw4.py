import numpy as np
import matplotlib.pyplot as plt
import shapely.geometry as shape
import simpy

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

# generate dots
def generate_random(polygon, number, seed):
    np.random.seed(seed)
    points = []
    minx, miny, maxx, maxy = polygon.bounds
    while len(points) < number:
        pnt = shape.Point(np.random.uniform(minx, maxx), np.random.uniform(miny, maxy))
        if polygon.contains(pnt):
            points.append(pnt)
    return points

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
Pm = 0      # dBm, power of mobile stations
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

# figure 1
fig1, ax1 = plt.subplots(2, 2)
fig1.set_figheight(8)
fig1.set_figwidth(10)
fig1.tight_layout(pad=5)

#-------------Problem 1---------------#
# generate cell and points
cell = generate_cell(0, 0)
points = generate_random(cell, 50, 0)
px, py = cell.exterior.xy
bs_x, bs_y = 0, 0
md_x = [point.x for point in points]
md_y = [point.y for point in points]

# plot the mobile devices and the central BS
ax1[0, 0].plot(px, py, color='red')
BS = ax1[0, 0].scatter(bs_x, bs_y, color="red")
MD = ax1[0, 0].scatter(md_x, md_y, color="blue", s=10)
ax1[0, 0].legend((BS, MD), ('BS', 'MD'))
ax1[0, 0].set_title('P.1 Location of Base Station and Mobile Devices')
ax1[0, 0].set_xlabel('Distance (m)')
ax1[0, 0].set_ylabel('Distance (m)')

#-------------Problem 2---------------#
N = 1.38e-23 * T * (BW / 50)
center_list = [[0, 0], [0, 500], [250*np.sqrt(3), 250], [250*np.sqrt(3), -250], [0, -500],
               [-250*np.sqrt(3), -250], [-250*np.sqrt(3), 250], [0, 1000], [250*np.sqrt(3), 750],
               [500*np.sqrt(3), 500], [500*np.sqrt(3), 0], [500*np.sqrt(3), -500],
               [250*np.sqrt(3), -750], [0, -1000], [-250*np.sqrt(3), -750], [-500*np.sqrt(3), -500],
               [-500*np.sqrt(3), 0], [-500*np.sqrt(3), 500], [-250*np.sqrt(3), 750]]

d = []
Shannon = []
for i in range(50):
    md_pos = [md_x[i], md_y[i]]
    di = distance(md_pos, [0, 0])
    P = twoRayGround(ht, hr, di) * Pb * Gt * Gr
    
    # SINR
    denom = 0
    for j in range(19):
        if j != 0:
            denom += pow(distance(center_list[j], md_pos), -4)
    CCI = pow(di, -4) / denom
    I = P / CCI
    nondbSINR = P / (I + N)

    # Shannon Capacity
    C = (BW / 50) * np.log2(1 + nondbSINR)

    Shannon.append(C)
    d.append(di)

# plot figure
ax1[0, 1].scatter(d, Shannon, s=10)
ax1[0, 1].set_title('P.2 Shannon Capacity vs Distance')
ax1[0, 1].set_xlabel('Distance (m)')
ax1[0, 1].set_ylabel('Shannon Capacity (bits/s)')

#-------------Problem 3---------------#
simtime = 1000  # 1000s
buffer = 2e9    # buffer size = 2G bits
CBR = {         # 0.5Mbit, 1Mbit, 2Mbit
    'low': 5e5,
    'medium': 1e6,
    'high': 2e6
}
poisson = {         # 0.5Mbit, 1Mbit, 2Mbit
    'low': 5e5,
    'medium': 1e6,
    'high': 2e6
}

lossProb = []
totalbit = 0
bitloss = 0
curbuffer = 0
eachbuffer = [0] * 50

def trafficLoad(type, arg):
    if type == 'cbr':
        return CBR[arg]
    elif type == 'poisson':
        return np.random.poisson(poisson[arg])

def trafficSimulation(env, type, arg):
    global totalbit
    global bitloss
    global curbuffer
    global eachbuffer
    while True:
        for i in range(50):
            bitrate = trafficLoad(type, arg)
            if bitrate >= Shannon[i]:
                diff = bitrate - Shannon[i]
                if curbuffer >= buffer:
                    bitloss += diff
                elif curbuffer + diff > buffer:
                    bitloss += curbuffer + diff - buffer
                    eachbuffer[i] += buffer - curbuffer
                    curbuffer = buffer
                else:
                    eachbuffer[i] += diff
                    curbuffer += diff
            else:
                if eachbuffer[i] > 0:
                    bitspace = Shannon[i] - bitrate
                    if bitspace > eachbuffer[i]:
                        curbuffer -= eachbuffer[i]
                        eachbuffer[i] = 0
                    else:
                        curbuffer -= bitspace
                        eachbuffer -= bitspace
            totalbit += bitrate
        yield env.timeout(1)

def bitlossProb(simtime, env, type, arg):
    global totalbit
    global bitloss
    global curbuffer
    global eachbuffer
    totalbit = 0
    bitloss = 0
    curbuffer = 0
    eachbuffer = [0] * 50
    env.process(trafficSimulation(env, type, arg))
    env.run(until=simtime)
    return bitloss / totalbit

# simulation
lossProb.append(bitlossProb(simtime, simpy.Environment(), 'cbr', 'low'))
lossProb.append(bitlossProb(simtime, simpy.Environment(), 'cbr', 'medium'))
lossProb.append(bitlossProb(simtime, simpy.Environment(), 'cbr', 'high'))

ax1[1, 0].bar([CBR['low'], CBR['medium'], CBR['high']], lossProb, width=1e5)
ax1[1, 0].set_title('P.3 bit loss probability vs traffic load')
ax1[1, 0].set_xlabel('traffic load')
ax1[1, 0].set_ylabel('bit loss probability')

#-------------------------------------#
plt.show()

# figure 2
fig2, ax2 = plt.subplots(2, 2)
fig2.set_figheight(8)
fig2.set_figwidth(10)
fig2.tight_layout(pad=5)
#--------------Bonus 1----------------#
# generate cell and points
cell = generate_cell(0, 0)
points = generate_random(cell, 50, 0)
px, py = cell.exterior.xy
bs_x, bs_y = 0, 0
md_x = [point.x for point in points]
md_y = [point.y for point in points]

# plot the mobile devices and the central BS
ax2[0, 0].plot(px, py, color='red')
BS = ax2[0, 0].scatter(bs_x, bs_y, color="red")
MD = ax2[0, 0].scatter(md_x, md_y, color="blue", s=10)
ax2[0, 0].legend((BS, MD), ('BS', 'MD'))
ax2[0, 0].set_title('B.1 Location of Base Station and Mobile Devices')
ax2[0, 0].set_xlabel('Distance (m)')
ax2[0, 0].set_ylabel('Distance (m)')

#--------------Bonus 2----------------#
N = 1.38e-23 * T * (BW / 50)
center_list = [[0, 0], [0, 500], [250*np.sqrt(3), 250], [250*np.sqrt(3), -250], [0, -500],
               [-250*np.sqrt(3), -250], [-250*np.sqrt(3), 250], [0, 1000], [250*np.sqrt(3), 750],
               [500*np.sqrt(3), 500], [500*np.sqrt(3), 0], [500*np.sqrt(3), -500],
               [250*np.sqrt(3), -750], [0, -1000], [-250*np.sqrt(3), -750], [-500*np.sqrt(3), -500],
               [-500*np.sqrt(3), 0], [-500*np.sqrt(3), 500], [-250*np.sqrt(3), 750]]

d = []
Shannon = []
for i in range(50):
    md_pos = [md_x[i], md_y[i]]
    di = distance(md_pos, [0, 0])
    P = twoRayGround(ht, hr, di) * Pb * Gt * Gr
    
    # SINR
    denom = 0
    for j in range(19):
        if j != 0:
            denom += pow(distance(center_list[j], md_pos), -4)
    CCI = pow(di, -4) / denom
    I = P / CCI
    nondbSINR = P / (I + N)

    # Shannon Capacity
    C = (BW / 50) * np.log2(1 + nondbSINR)

    Shannon.append(C)
    d.append(di)

# plot figure
ax2[0, 1].scatter(d, Shannon, s=10)
ax2[0, 1].set_title('B.2 Shannon Capacity vs Distance')
ax2[0, 1].set_xlabel('Distance (m)')
ax2[0, 1].set_ylabel('Shannon Capacity (bits/s)')

#--------------Bonus 3----------------#
lossProb = []

lossProb.append(bitlossProb(simtime, simpy.Environment(), 'poisson', 'low'))
lossProb.append(bitlossProb(simtime, simpy.Environment(), 'poisson', 'medium'))
lossProb.append(bitlossProb(simtime, simpy.Environment(), 'poisson', 'high'))

ax2[1, 0].bar([poisson['low'], poisson['medium'], poisson['high']], lossProb, width=1e5)
ax2[1, 0].set_title('B.3 bit loss probability vs traffic load')
ax2[1, 0].set_xlabel('traffic load')
ax2[1, 0].set_ylabel('bit loss probability')

#-------------------------------------#
plt.show()