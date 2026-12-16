import yaml


def convert_yaml():
    with open("ndt_pose.yaml","r") as file_handler:
        data = file_handler.read()

    split_data = data.split("---")[0:-1]

    lenght = len(split_data)

    string_to_save = ""
    for idx, line in enumerate(split_data):
        print(str(round(idx/lenght * 100)) + "%", end="\r")

        point = yaml.load(line, Loader=yaml.SafeLoader)

        line = ""
        line += "{val:.12E} ".format(val=point["pose"]["position"]["x"])
        line += "{val:.12E} ".format(val=point["pose"]["position"]["y"])
        line += "{val:.12E}".format(val=point["pose"]["position"]["z"])
        line += "\n"

        string_to_save += line

    with open("points.poly","w") as fh:
        fh.write(string_to_save)

def read_polyline(filepath: str, invert: bool=False) -> list:
    """Reads out the target polyline and returns a list of x, y and z coordinates."""

    with open(filepath, encoding="utf-8") as fh:
        data = fh.read()
        lines = data.split("\n")

    points = []
    for line in lines:
        parts = line.split(" ")
        if len(parts) < 3:
            continue

        for ind, element in enumerate(parts):
            parts[ind] = float(element)

        point = {"x": parts[0], "y": parts[1], "z": parts[2]}
        points.append(point)

    if invert:
        points = list(reversed(points))

    return points