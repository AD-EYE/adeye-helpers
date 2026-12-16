import os
import math
import matplotlib.pyplot as plt

filedir = "Polyline_nov_26"
line_files = ["lane1.poly", "lane2.poly"]
#for i in range(62):
#    line_files.append(os.path.join(filedir, "Part" + str(i+1) + ".poly"))

all_x = []
all_y = []
all_z = []

c1 = 0
for line_file in line_files:
    with open(line_file) as filedata:
        lines = filedata.readlines()

    c2 = 0
    for line in lines:
        xyz = line.split(" ")
        new_x = float(xyz[0])
        new_y = float(xyz[1])
        new_z = float(xyz[2])
        if c1 > 0:
            if c2 == 0:
                all_x[-1] = (new_x + all_x[-1])/2
                all_y[-1] = (new_y + all_y[-1])/2
                all_z[-1] = (new_z + all_z[-1])/2
                c2 += 1
                continue
        all_x.append(new_x)
        all_y.append(new_y)
        all_z.append(new_z)

    c1 += 1

points_count = len(all_x)

all_k = []
for i in range(points_count):
    if i == 0:
        continue

    angle = math.atan2(all_y[i] - all_y[i-1], all_x[i] - all_x[i-1])
    if angle < 0:
        angle += math.pi
    all_k.append(angle)

zeroes_x = []
zeroes_y = []
sharps_x = []
sharps_y = []

for i, _ in enumerate(all_k):
    if i==0:
        continue

    if all_k[i] == 0.0:
        zeroes_x.append(all_x[i-1])
        zeroes_y.append(all_y[i-1])

    if abs(all_k[i] - all_k[i-1]) > 1.5:
        sharps_x.append(all_x[i-1])
        sharps_y.append(all_y[i-1])

plt.plot(all_x, all_y, "b.-")
plt.plot(zeroes_x, zeroes_y, "r*")
plt.plot(sharps_x, sharps_y, "g*")

plt.show()

#point_data = ""
#for i in range(len(all_x)):
#    line = ""
#    line += f"{all_x[i]:.12E} "
#    line += f"{all_y[i]:.12E} "
#    line += f"{all_z[i]:.12E}"
#    line += "\n"
#    point_data += line
#print(point_data)

#with open("merged_polyline.poly", "w") as filehandle:
#    filehandle.write(point_data)

