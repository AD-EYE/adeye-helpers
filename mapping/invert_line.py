
with open("poly_files/from_brinell.poly", "r", encoding="utf-8") as fh:
    data = fh.readlines()

points_nbr = len(data)

flipped = ""
for i in range(points_nbr):
    flipped += data[points_nbr-i-1]

with open("poly_files/from_brinell_flipped.poly", "w", encoding="utf-8") as fh:
    fh.write(flipped)