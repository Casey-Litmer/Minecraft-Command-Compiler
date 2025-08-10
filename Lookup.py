import copy
import numpy as np


def command_block_type_names(string):
    if string == "normal":
        return "command_block"
    if string == "chain":
        return "chain_command_block"
    if string == "repeat":
        return "repeating_command_block"
    if string == "redstone":
        return "diamond_block"
    if string == "cart":
        return "command_block_minecart"
    return string


def dir_lookup(dx, dz, dy):
    if dy:
        return ["south","north"][int((1+abs(dy)*dy)/2)]
    if dz:
        return ["down","up"][int((1+abs(dz)*dz)/2)]
    if dx:
        return ["west","east"][int((1+abs(dx)*dx)/2)]


def closure_check(string):
    L = R = 0
    for i in string:
        if i in "{([":
            L += 1
        if i in "}])":
            R += 1
    return L - R


def thread_quotes(string, char = "\""):
    closed = closure_check(string)
    if closed != 0:
        print("Unmatched Brackets")
        print((closed > 0) * "Too many left" + (closed < 0) * "Too many right")
        raise SyntaxError
    b_depth = 0
    b_depths = []
    hierarchy = {}

    #Build Bracket Depth Map#
    for c in string:
        if c in "{[(":
            b_depth += 1
        b_depths.append(b_depth)
        if c in "}])":
            b_depth -= 1

    #Recursive Pair:Depth builder#
    def find_quotes(q_depth, start = 0):           #q_depth: recursion depth = depth of " " nestings
        first = last = None                        #start: index that the string search picks back up at
        for n, c in enumerate(string):             #function returns last position it lands on for parent method to update
            if last != None and q_depth > 0 and b_depths[n] < b_depths[last]:
                return n
            if c == char and n >= start:
                if first == None:
                    first = n
                    q_depth += 1
                    last = None
                elif b_depths[n] > b_depths[first]:
                    start = find_quotes(q_depth, n)      #recursion call here
                elif b_depths[n] == b_depths[first]:
                    last = n
                    pair = (first, last)
                    hierarchy.update({pair: q_depth-1})
                    q_depth -= 1
                    first = None

    find_quotes(0)
    return hierarchy

#s = '{{ "{""""}" ("{"{"[]"()}"}")} "" { "" }}'
#s = '{"{{" "}({{[ ]( )}""([ ]"({" "})")}[ ])}":D"[ ]"}'
#s = '{"{""""}" ("")}'
#thread_quotes(s)

def inject_escapes(string, hierarchy):
    new_string = string
    N = len(string) - 1
    new_dict = {}
    numEsc = 0
    #Expand pairs into index:depth #
    for i in hierarchy:
        new_dict.update({i[0]:hierarchy[i]})
        new_dict.update({i[1]:hierarchy[i]})
    #INJECT!#
    for n, c in enumerate(string[::-1]):
        if N - n in new_dict:
            new_string = new_string[:N-n] + "\\" * (2 ** new_dict[N-n] - 1) + new_string[N-n:]
            numEsc += 2 ** new_dict[N-n] - 1
    #print(f"\nNumber of \\escapes\\: {numEsc}")
    return new_string



def format_relative_position(string, Dim, p_v = [0,0,0]):
    string = string.strip() + " "  #Add extra space so it doesnt glitch out
    values = []

    def inject_format(string, n = 0, vn = 0):
        def get_value(n, l = ["0"]):
            wh = {"w":0,"h":1}
            if n >= len(string) or string[n] not in "0123456789-+.wh":
                return (l, n)                                                                    #break tree when done
            elif string[n] in "-+":
                return get_value(n+1, l + [string[n]])                                           #add new value
            elif string[n] in "wh":
                v = Dim[wh[string[n]]]
                if v < 0:
                    if  l[-1] == "-":
                        v *= -1; l[-1] = ""
                    else:
                        return get_value(n + 1, l + [str(v)])                                    #create new value if not signed
                return get_value(n+1, l[:-1]+[l[-1] + str(v)])                                   #add dimension value to sign
            else:
                return get_value(n+1, l[:-1]+[l[-1] + string[n]])                                #add new character to value

        if string[n] == "~":
            value_idx_pair = get_value(n + 1)                                                    #get the value for the coordinate
            vals = value_idx_pair[0]; length = value_idx_pair[1] - (n + 1)
            vals = [float(val) for val in vals]; val = sum(vals)
            values.append(p_v[vn % 3] + val)

            string = inject_format(string, n+1, vn+1)                                            #go to next ~

            string = string[:n+1] + str(p_v[vn % 3] + val) + string[n+1+length:]
        elif string[n] == "$":                                   #used only if there are >1 "$"
            new_pv = [p_v[i]-values[-3:][i] for i in range(3)]
            string = string[:n] + format_relative_position(string[n:], Dim, new_pv)              #format nested coordinates with updated position
        elif string[n] == "#":
            return string[:n] + string[n+1:]                                                     #Do not format after this
        elif n+1 < len(string):
            string = inject_format(string, n+1, vn)                                              #go to next character
        return string

    if "$" in string:
        start = string.index("$")
        new_string = inject_format(string[start+1:]).strip()
        return string[:start] + new_string
    return string.strip()





def make_datapack(string):
    data = {
        "pools": [
            {
                "rolls": 1,
                "entries": [
                    {
                        "type": "item",
                        "name": "minecraft:command_block",
                        "functions": [
                            {
                                "function": "minecraft:set_nbt",
                                "tag": "{BlockEntityTag:{Command:" + string + "}}"
                            }
                        ]
                    }
                ]
            }
        ]
    }
    return data
