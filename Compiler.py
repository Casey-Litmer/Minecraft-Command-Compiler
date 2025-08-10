import os
import numpy as np
import Lookup as LU


class File:
    def __init__(self, file, embedded = False):
        self.running = True
        self.embedded = embedded
        self.mode = ""
        self.path = os.getcwd()
        self.file = open(file)
        self.lines = self.file.readlines()
        self.lines = [line.strip("\n") for line in self.lines]
        self.file.close()

        self.init_stacks = []
        self.core_stacks = []
        self.post_stacks = []
        self.stacks = []
        self.code = ""

        self.step = 0
        self.depth = 0

        self.Dim = [0, 0]  # : [w, h]
        self.variables = {}
        self.core_size = 0
        self.forceload = False
        self.source = False
        self.outer_block = "quartz_block"
        self.inner_block = "stone"

        self.core = CoreBuilder(self)


    def combine_stack_lists(self):
        self.stacks =  self.init_stacks + self.core_stacks + self.post_stacks


    def preconfigure(self):
        """Read Dimensions and inject some manditory init lines"""
        n = 0
        while n < len(self.lines):
            if self.lines[n][:4] == "Dim ":
                self.Dim = [int(self.lines[n][4:5]), int(self.lines[n][6:7])]
                self.Dim = [max(self.Dim[0], 2), max(self.Dim[1], 2)]

            if self.lines[n][:7] == "Blocks ":
                block_names = self.lines[n][7:].split(" ")
                self.outer_block = block_names[0]
                self.inner_block = block_names[1]

            if self.lines[n][:4] == "Var ":
                var_name = self.lines[n][4:self.lines[n].index(':')].strip()
                var_val = self.lines[n][self.lines[n].index(':')+1:].strip()
                self.variables[fr"\*{var_name}\*"] = var_val

            # if self.lines[n].strip() == "FORCELOAD":
            #    self.forceload = True

            if self.lines[n].strip() == "Include Source":
                self.source = True

            if self.lines[n].strip() == "SETUP":
                #if self.forceload:
                #    self.lines.insert(n + 1, "forceload add ~ ~")    #not necessary but might be later
                if self.source:
                    self.lines.insert(n + 1, "$data merge block ~ ~ ~ {auto:0}")               # turn off source block
                    self.lines.insert(n + 1, "$clone ~ ~ ~ ~ ~ ~ ~1 ~-1 ~ replace move")       # move source block
                self.lines.insert(n + 1, "$fill ~-1 ~-1 ~-1 ~w+2 ~-2 ~1 " + self.outer_block)  # create floor
                self.lines.insert(n + 1, "$fill ~-2 ~-1 ~-2 ~w+3 ~h+5 ~2 air outline")         # clear area

            if self.lines[n].strip(" ^") == "POST":                                            # decorative pillars
                self.lines.insert(n + 1, "$fill ~w+1 ~ ~1 ~w+2 ~h ~1 " + self.outer_block)
                self.lines.insert(n + 1, "$fill ~w+1 ~ ~-1 ~w+2 ~h ~-1 " + self.outer_block)
                self.lines.insert(n + 1, "$fill ~-1 ~ ~1 ~ ~h ~1 " + self.outer_block)
                self.lines.insert(n + 1, "$fill ~-1 ~ ~-1 ~0 ~h ~-1 " + self.outer_block)
                #if self.forceload:
                #    self.lines.insert(n + 1, "forceload remove ~ ~")

            n += 1


    def set_end_caps(self):
        last_stack = []
        last_stack.append(Command("kill @e[type=command_block_minecart,distance=..1]"))
        last_stack.append(Command("fill ~ ~ ~ ~ ~-1 ~ air"))
        last_stack.append(Command("REDSTONE"))
        last_stack.append(Command(f"$fill ~-1 ~-1 ~-1 ~w+2 ~h+2 ~1 " + self.inner_block + " replace air", meta = {"type":"repeat","auto":"0"}, pos = [0,2,0]))
        last_stack.append(Command(f"$fill ~ ~ ~ ~w ~h ~ redstone_block replace diamond_block", meta = {"type": "chain"}, pos = [0,3,0]))
        last_stack.append(Command(f"$fill ~-1 ~h+1 ~-1 ~w+2 ~h+2 ~1 " + self.outer_block + " replace air", meta={"facing": "down"}, pos = [0,4,0]))
        last_stack.append(Command("END"))

        for block in last_stack:
            block.format_relative_positions(self.Dim)

        def join_stack(block, n=0):
            if n + 1 < len(last_stack):
                x = block.join_passengers(join_stack(last_stack[n + 1], n + 1))
            else:
                x = last_stack[n]
            return x

        last_stack_code = "summon falling_block ~ ~2 ~ " + join_stack(last_stack[0]).code
        self.stacks.append(Command(last_stack_code, meta = {"type":"cart"}))
        self.stacks.append(Command("fill ~ ~ ~ ~ ~-2 ~ air", meta={"type": "cart"}))

    @staticmethod
    def remove_keywords(code):
        code = code.replace(",Passengers:[{id:'snowball',Passengers:[END]}]", "")
        code = code.replace("^","")
        return code

    def get_code(self):
        for command in self.stacks:
            command.format_relative_positions(self.Dim)
            command.code = command.get_code()

        self.code = "summon falling_block ~ ~1 ~ {BlockState:{Name:'redstone_block'},Passengers:[{id:'falling_block',BlockState:{Name:'activator_rail'},Passengers:["
        self.code += ",".join([block.code for block in self.stacks])
        self.code += "]}]}"

        self.code = self.remove_keywords(self.code)
        return self.code


    def read_line(self, static = False):
        try:
            line = self.lines[self.step]
            if self.mode != "CORE" or line.strip():
                print(f"{self.step} line: {line}")
        except IndexError:
            self.running = False
            return None

        self.step += 1

        if line.strip() == "":
            if self.mode == "CORE" and self.core_size < self.Dim[0]*self.Dim[1]:
                self.step -= 1
                return ""
            self.mode = "NONE"
            return None

        if line[0] == "#":
            return self.read_line()    #returns the next line

        elif (line[0] == "^" and self.embedded and line[:2] != "^^") or (not self.embedded and line[:2] == "^^"):
            return self.read_line()         #(^) will not run for embedded compilers
                                            #(^^) will only run for embedded compilers
        elif line.strip() == "SETUP":
            self.mode = "SETUP"
            return None

        elif line.strip() == "CORE":
            self.mode = "CORE"
            print("building core")
            while self.core_size < self.Dim[0] * self.Dim[1]:
                self.core_size += 1
                self.core.blocks.append(Command(self.inject_var(self.read_line())))  # sends all the input commands to the corebuilder
                self.core_stacks.append(Command(meta = {"type":"cart"}, pos = [0,2,0]))
            print("finished building core")
            return None

        elif line.strip(" ^") == "POST":
            self.mode = "POST"
            return None

        elif line.strip() == "OFF":
            return ""
        elif line.strip() == "REDSTONE":
            return "REDSTONE"

        if self.mode == "SETUP":
            self.init_stacks.append(Command(self.inject_var(line), meta = {"type":"cart"}, pos = [0,2,0]))
            return line
        if self.mode == "POST":
            self.post_stacks.append(Command(self.inject_var(line), meta = {"type":"cart"}, pos = [0,2,0]))
            return line

        return line
    

    def inject_var(self, line):
        if line == None:
            return line
        updated_line = line
        for var, val in self.variables.items():
            if var in line:
                updated_line = updated_line.replace(var, val)
        return updated_line


class CoreBuilder:
    def __init__(self, file):
        self.file = file
        self.code = ""
        self.blocks = []
        #self.blocks = self.get_blocks()
        self.blocks_arranged = []

    def format_relative_positions(self, array):
        for x in range(array.shape[0]):
            for y in range(array.shape[1]):
                block = array[x,y]
                block.pos = [1 + x, y, 0]
                block.code = LU.format_relative_position(block.code, self.file.Dim, [-x-1, -y, 0])

    def arrange_stacks_v1(self):
        #, Rot
        #dir_lookup = LU.rotate(LU.dir_lookup, Rot)
        array = np.full((self.file.Dim[0], self.file.Dim[1]), None)
        print(f"\ncore size: {len(self.blocks)}")

        def snake(x,z,n):
            if n >= len(self.blocks):
                return 0
            if (n == 0 or self.blocks[n-1].meta["type"] == "redstone") and self.blocks[n].meta["type"] != "redstone":
                self.blocks[n].meta["type"] = "repeat"
                self.blocks[n].meta["auto"] = "0"
            elif self.blocks[n].meta["type"] != "redstone":
                self.blocks[n].meta["type"] = "chain"

            array[x, z] = self.blocks[n]
            self.blocks[n].meta["facing"] = LU.dir_lookup((-1) ** z, 0, 0)

            if 0 <= x+(-1)**z < self.file.Dim[0]:
                snake(x+(-1)**z, z, n+1)
            elif z + 1 < self.file.Dim[1]:
                array[x, z].meta["facing"] = LU.dir_lookup(0, 1, 0)
                snake(x, z+1, n+1)

        snake(0,0,0)
        return array


    def update_stacks(self, array):
        self.blocks_arranged = []
        self.format_relative_positions(array)

        for x in range(array.shape[0]):
            for y in range(array.shape[1]):
                self.blocks_arranged.append(array[x, y])

        for n, block in enumerate(self.file.core_stacks):
            block.code = self.blocks_arranged[n].get_code()



class Command:
    def __init__(self, code = "", pos = [0,0,0], meta = {}, type = None):
        self.type = type
        self.code = code
        self.pos = pos
        if code == None:
            self.code = ""
        #meta data
        self.meta = {
            "facing": "default",
            "type": "normal",
            "auto": "1",
            "depth": "1",
            "conditional":"false"
        }
        for i in meta:
            self.meta[i] = meta[i]
        if self.code == "REDSTONE":
            self.meta["type"] = "redstone"
        if self.code and self.code[0] == ">":
            self.code = self.code[1:]
            self.meta["conditional"] = "true"

    def format_relative_positions(self, Dim):
        self.code = LU.format_relative_position(self.code, Dim, [-p for p in self.pos])

    def get_code(self):
        CODE = self.code

        Q = "\'"
        if "'" in CODE:  # switches quotations for core and nested inputs
            Q = "\""

        if self.meta["type"] == "cart":
            return "{id:'command_block_minecart',Command:" + Q + CODE + Q + "}"
        else:
            type_meta = LU.command_block_type_names(self.meta["type"])

            string = f"setblock ~{self.pos[0]} ~{self.pos[1]-2} ~{self.pos[2]} " + type_meta
            properties = []
            if self.meta["type"] != "redstone":
                properties.append(f"facing={self.meta["facing"]}") if self.meta["facing"] != "default" else 0
                properties.append(f"conditional={self.meta["conditional"]}") if self.meta["conditional"] == "true" else 0
                string += "[" + ",".join(properties) + "]" if properties else ""
                string += "{"
                string += f"auto:1," if self.meta["auto"] == "1" else ""
                string += "Command:" + Q + CODE + Q + "}"
            return string

    def join_passengers(self, other):
        if self.meta["type"] == "cart":
            print("Carts do not Compose Passengers!")
            raise TypeError

        CODE = self.code
        NEXT = other.code

        type_meta = LU.command_block_type_names(self.meta["type"])
        Q = "\'"
        if "'" in CODE:  # switches quotations for core and nested inputs
            Q = "\""

        string = "{BlockState:{Name:'" + type_meta + "'"

        if self.meta["type"] != "redstone":
            properties = []
            properties.append("facing:'" + self.meta["facing"] + "'") if self.meta["facing"] != "default" else 0
            properties.append("conditional:'" + self.meta["conditional"] + "'") if self.meta["conditional"] == "true" else 0
            if properties:
                string += ",Properties:{" + ",".join(properties) + "}"

        string += "},id:'falling_block',"

        if self.meta["type"] != "redstone":
            string += "TileEntityData:{auto:" + self.meta["auto"] + ",Command:" + Q + CODE + Q + "},"

        string += "Passengers:[{id:'snowball',Passengers:[" + NEXT + "]}]}"

        return Command(string)


