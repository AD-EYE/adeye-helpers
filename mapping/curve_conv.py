"""Script that converts a CloudCompare polyline (.poly) into a vector map for Autoware."""
import os
import glob
import math
import argparse

from road import CurvedRoad
from vmap import VectorMap
from preproc import RoadProcessor

def create_parser():
    """Create a parser object"""
    parser = argparse.ArgumentParser(description="Parser for the polyline to vector map converter.")
    parser.add_argument("--filepath", "-f", type=str, required=True, help="Path to .poly file.")
    parser.add_argument("--output", "-o", type=str, default="", help="Path to output directory.")
    parser.add_argument("--plot", "-p", action="store_true", help="Plot result?")
    parser.add_argument("--invert", action="store_true", help="Invert the polyline direction?")
    my_args = parser.parse_args()
    return my_args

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

def create_roads(points: list, starting_i = 0) -> dict:
    """Convert points list into a dictionary of CurvedRoad objects"""

    roads = {}
    segments_count = len(points) - 1
    end_dir = 0.0
    for i in range(segments_count):

        start_dir = end_dir # New start direction is the same as the last end direction
        end_dir1 = math.atan2(points[i+1]["y"] - points[i]["y"], points[i+1]["x"] - points[i]["x"])

        # Special case: last segment
        if i == segments_count - 1:
            end_dir = end_dir1
        else:
            end_dir2 = math.atan2(points[i+2]["y"] - points[i+1]["y"], points[i+2]["x"] - points[i+1]["x"])
            end_dir = (end_dir1 + end_dir2) / 2

        # Special case: first segment
        if i == 0:
            start_dir = end_dir

        length = math.sqrt((points[i+1]["x"] - points[i]["x"])**2 + (points[i+1]["y"] - points[i]["y"])**2)

        x0 = points[i]["x"]
        y0 = points[i]["y"]
        h = start_dir
        rh = end_dir - start_dir
        cp1 = length/4
        cp2 = length/4
        dx = math.cos(start_dir) * (points[i+1]["x"] - points[i]["x"]) + math.sin(start_dir) * (points[i+1]["y"] - points[i]["y"])
        dy = -math.sin(start_dir) * (points[i+1]["x"] - points[i]["x"]) + math.cos(start_dir) * (points[i+1]["y"] - points[i]["y"])

        road_id = "CurvedRoad_" + str(i + starting_i)
        lw = 3.0
        nbr_of_lanes = 1
        lanes_in_x_dir = 0
        Vmax = 50
        Stl = []
        cw = []

        new_road = CurvedRoad(road_id, x0, y0, h, rh, cp1, cp2, dx, dy, lw, nbr_of_lanes, lanes_in_x_dir, Vmax, Vmax, Stl, cw)
        roads[road_id] = new_road

    return roads

def create_vectormap(roads: dict, output_folder: str, plot: bool = False):
    """Convert a dictionary of Road objects into a vector map."""

    print("Creating vector map components...")
    roads_processor = RoadProcessor(roads)
    roads_processor.create_lanes()
    vector_map = VectorMap()
    crosswalks = vector_map.make_Area(roads_processor.crosswalks)
    for lane in roads_processor.lanes:
        vector_map.make_lane(crosswalks, lane.SpeedLimit, lane.RefSpeed, lane.get_lanes(), junction_end=lane.get_junction_end(), junction_start=lane.get_junction_start())
    vector_map.make_crosswalk(crosswalks)
    vector_map.make_Stoplines(roads_processor.stoplines)

    print("Merging points that are too close...")
    vector_map.merge_redundant_points()
    print("Removing lanes with only one point...")
    vector_map.remove_one_point_lanes()
    print("Rebuilding lanes connections...")
    vector_map.rebuild_lane_conections()
    if output_folder != "":
        if not output_folder.endswith("/"):
            output_folder += "/"
        print("Writing csv files...")
        vector_map.export(output_folder)
    if plot:
        vector_map.plot()

if __name__ == "__main__":
    my_args = create_parser()

    if my_args.output == "" and my_args.plot is False:
        print("Warning: no output will be saved or shown.")

    if my_args.filepath.endswith(".poly"):
        poly_files = [my_args.filepath]
    else:
        poly_files = glob.glob(os.path.join(my_args.filepath, "*.poly"))

    print("Converting lane(s): " + str(poly_files))
    all_roads = {}
    for poly_file in poly_files:
        points = read_polyline(poly_file, my_args.invert)
        roads = create_roads(points, starting_i=len(all_roads))
        all_roads.update(roads)

    create_vectormap(all_roads, my_args.output, my_args.plot)
