import matplotlib.pyplot as plt
filename = "mariehall_25_03_27.pcd"

with open(filename) as fh:
    a = fh.read().split("\n")
"110.36157 6.841855 -71.082825 16"
x = []
y = []
z = []

for line in a:
    if len(line) and line[0].isnumeric():
        coords = line.split(" ")
        if float(coords[2]) < -10.0:
            print(line)
