import numpy as np


########################################################################################
# This is a script I use to calculate positions for nether portal linkages.
# I didn't have another place to put it so I left it here.  Maybe it will be helpful
# to someone :)
########################################################################################

def main():
    loader_o = np.array((-2, 115, 224))
    #loader_n = np.array(())  #Find a way to shuffle the free variable

    gate_o = np.array((113, 68, 203))
    gate_n = np.array((4, 129, 13))

    #loader_n (P) bounds
    range_x = (-32, 32)
    range_y = (100, 170)
    range_z = (28-32, 28+32)


    valid_positions = []

    for y in range(*range_y):
        for x in range(*range_x):
            for z in range(*range_z):

                #print(int(dist(N2O(P), loader_o)), int(dist(N2O(P), gate_o)))
                #print(int(dist(O2N(gate_o), gate_n)), int(dist(O2N(gate_o), P)))

                valid_neighbors = 0

                for dx in range(-1,2):
                    for dz in range(-1,2):

                        # + shape rotations
                        if dx*dz == 0:

                            P = np.array((x+dx, y, z+dz))

                            #loader_n -> loader_o
                            if dist(N2O(P), loader_o) < dist(N2O(P), gate_o) and bounded(257, N2O(P), loader_o):
                                #gate_n -> gate_o
                                if dist(N2O(gate_n), gate_o) < dist(N2O(gate_n), P):
                                    #gate_o -> gate_n
                                    if dist(O2N(gate_o), gate_n) < dist(O2N(gate_o), P):
                                        #loader_o -> loader_n
                                        if dist(O2N(loader_o), P) < dist(O2N(loader_o), gate_n) and bounded(33, O2N(loader_o), P):
                                            valid_neighbors += 1


                P = np.array((x, y, z))

                if valid_neighbors == 5:
                    valid_positions.append(P)


    #Show Valid Positions
    sorted_by_distance = sorted(valid_positions, key= lambda p: dist(p, gate_n))
    sorted_by_y = sorted(valid_positions, key= lambda p: p[1])

    for i, u in zip(reversed(sorted_by_distance), sorted_by_y):
        print(f"{int(dist(i, gate_n))}: {i}      y: {u}")

    print("Valid Positions: ", len(valid_positions))



#---------------------------------------------------------------------------------------------------------------------

def dist(P1, P2) -> float:
    return (sum(map(lambda x: x**2, P2 - P1)))**0.5


def bounded(w, C, P) -> bool:
    return (C[0] - w/2) < P[0] < (C[0] + w/2) and (C[2] - w/2) < P[2] < (C[2] + w/2)


def N2O(P) -> np.array:
    return np.array((8*P[0], P[1], 8*P[2]))

def O2N(P) -> np.array:
    return np.array((P[0]/8, P[1], P[2]/8))



#######################################################################################################################

if __name__ == "__main__":
    main()