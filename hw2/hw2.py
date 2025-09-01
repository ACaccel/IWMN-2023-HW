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

# figure 1
fig1, ax1 = plt.subplots(2, 2)
fig1.set_figheight(8)
fig1.set_figwidth(10)
fig1.tight_layout(pad=5)

#-------------Problem 1.1---------------#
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
ax1[0, 0].set_title('P1.1 Location of Base Station and Mobile Devices')
ax1[0, 0].set_xlabel('Distance (m)')
ax1[0, 0].set_ylabel('Distance (m)')

#-------------Problem 1.2---------------#
# received power
PrW = []
Pr = []
d = []
for i in range(50):
    di = np.sqrt(md_x[i]*md_x[i] + md_y[i]*md_y[i])
    P = twoRayGround(ht, hr, di) * Pb * Gt * Gr
    PrW.append(P)
    Pr.append(WtodB(P))
    d.append(di)

# plot figure
ax1[0, 1].scatter(d, Pr, s=10)
ax1[0, 1].set_title('P1.2 Received Power vs Distance')
ax1[0, 1].set_xlabel('Distance (m)')
ax1[0, 1].set_ylabel('Received Power (dB)')

#-------------Problem 1.3---------------#
# SINR
N = 1.38e-23 * T * BW
SINR = []
for i in range(50):
    Q = np.sqrt(3) * ((ISD/2) / d[i]) # Q = D/r * r/d
    CCI = 1 / (2 * (pow(Q-1, -4) + pow(Q, -4) + pow(Q+1, -4)))
    I = PrW[i] / CCI
    SINR.append(WtodB(PrW[i] / (I + N)))

# plot figure
ax1[1, 0].scatter(d, SINR, s=10)
ax1[1, 0].set_title('P1.3 SINR vs Distance')
ax1[1, 0].set_xlabel('Distance (m)')
ax1[1, 0].set_ylabel('SINR (dB)')

#---------------------------------------#
plt.show()

# figure 2
fig2, ax2 = plt.subplots(2, 2)
fig2.set_figheight(8)
fig2.set_figwidth(10)
fig2.tight_layout(pad=5)

#-------------Problem 2.1---------------#
# Same as Problem 1.1
ax2[0, 0].plot(px, py, color='red')
BS = ax2[0, 0].scatter(bs_x, bs_y, color="red")
MD = ax2[0, 0].scatter(md_x, md_y, color="blue", s=10)
ax2[0, 0].legend((BS, MD), ('BS', 'MD'))
ax2[0, 0].set_title('P2.1 Location of Base Station and Mobile Devices')
ax2[0, 0].set_xlabel('Distance (m)')
ax2[0, 0].set_ylabel('Distance (m)')

#-------------Problem 2.2---------------#
# received power
PrW = []
Pr = []
d = []
for i in range(50):
    di = np.sqrt(md_x[i]*md_x[i] + md_y[i]*md_y[i])
    P = twoRayGround(ht, hr, di) * Pm * Gt * Gr
    PrW.append(P)
    Pr.append(WtodB(P))
    d.append(di)

# plot figure
ax2[0, 1].scatter(d, Pr, s=10)
ax2[0, 1].set_title('P2.2 Received Power vs Distance')
ax2[0, 1].set_xlabel('Distance (m)')
ax2[0, 1].set_ylabel('Received Power (dB)')

#-------------Problem 2.3---------------#
# SINR
N = 1.38e-23 * T * BW
SINR = []
for i in range(50):
    denom = 0
    for j in range(50):
        if j != i:
            denom += pow(d[j], -4)
    CCI = pow(d[i], -4) / denom
    I = PrW[i] / CCI
    SINR.append(WtodB(PrW[i] / (I + N)))

# plot figure
ax2[1, 0].scatter(d, SINR, s=10)
ax2[1, 0].set_title('P2.3 SINR vs Distance')
ax2[1, 0].set_xlabel('Distance (m)')
ax2[1, 0].set_ylabel('SINR (dB)')

#---------------------------------------#
plt.show()

#-------------Problem B.1---------------#
# figure 3
fig3, ax3 = plt.subplots()
fig3.set_figheight(8)
fig3.set_figwidth(10)

center_list = [[0, 0], [0, 500], [250*np.sqrt(3), 250], [250*np.sqrt(3), -250], [0, -500],
               [-250*np.sqrt(3), -250], [-250*np.sqrt(3), 250], [0, 1000], [250*np.sqrt(3), 750],
               [500*np.sqrt(3), 500], [500*np.sqrt(3), 0], [500*np.sqrt(3), -500],
               [250*np.sqrt(3), -750], [0, -1000], [-250*np.sqrt(3), -750], [-500*np.sqrt(3), -500],
               [-500*np.sqrt(3), 0], [-500*np.sqrt(3), 500], [-250*np.sqrt(3), 750]]
cells = []
cell_points = [] # size: 19 x 50

# plot points
for i in range(19):
    cell = generate_cell(center_list[i][0], center_list[i][1])
    points = generate_random(cell, 50, i)
    cells.append(cell)
    px, py = cell.exterior.xy
    print('px', px, 'py', py)
    ax3.plot(px, py, color='red')
    md_x = [point.x for point in points]
    md_y = [point.y for point in points]
    BS = ax3.scatter(center_list[i][0], center_list[i][1], color="red")
    MD = ax3.scatter(md_x, md_y, color="blue", s=10)
    ax3.legend((BS, MD), ('BS', 'MD'))

    oneCellPoints = []
    for j in range(50):
        tempPoint = [md_x[j], md_y[j]]
        oneCellPoints.append(tempPoint)
    cell_points.append(oneCellPoints)    

ax3.set_title('PB.1 Location of Base Station and Mobile Devices')
ax3.set_xlabel('Distance (m)')
ax3.set_ylabel('Distance (m)')

#-------------Problem B.2---------------#
# figure 4
fig4, ax4 = plt.subplots()
fig4.set_figheight(8)
fig4.set_figwidth(10)

# received power
PrW = []
Pr = []
d = []
for i in range(19):
    for j in range(50):
        dj = distance(cell_points[i][j], center_list[i])
        P = twoRayGround(ht, hr, dj) * Pm * Gt * Gr
        PrW.append(P)
        Pr.append(WtodB(P))
        d.append(dj)

# plot figure
ax4.scatter(d, Pr, s=10)
ax4.set_title('PB.2 Received Power vs Distance')
ax4.set_xlabel('Distance (m)')
ax4.set_ylabel('Received Power (dB)')

#-------------Problem B.3---------------#
# figure 4
fig5, ax5 = plt.subplots()
fig5.set_figheight(8)
fig5.set_figwidth(10)

# SINR
N = 1.38e-23 * T * BW
SINR = []
for i in range(19):
    for j in range(50):
        denom = 0
        index = 50*i + j
        for k in range(19*50):
            if k != index:
                dk = distance(cell_points[k//50][k%50], center_list[i])
                denom += pow(dk, -4)
        CCI = pow(d[index], -4) / denom
        I = PrW[index] / CCI
        SINR.append(WtodB(PrW[index] / (I + N)))

# plot figure
ax5.scatter(d, SINR, s=10)
ax5.set_title('PB.3 SINR vs Distance')
ax5.set_xlabel('Distance (m)')
ax5.set_ylabel('SINR (dB)')

#---------------------------------------#
plt.show()