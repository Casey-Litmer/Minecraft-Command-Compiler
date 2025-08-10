import Compiler as cp
import Lookup as LU



def format_embeddings(code):
    """Injects a script inside 'EMBED << (...)' block"""
    code_ = code
    codes = []
    while "EMBED << (" in code_:
        i1 = code_.index("EMBED << (") + 10
        endQ = lambda s, i: i if s[i] == ")" else endQ(s,i+1)
        i2 = endQ(code_,i1)
        name = code_[i1:i2]

        comp = compile(name, embedded = True)
        code_ = code_[:i1-10] + comp[0]["code"] + code_[i2+1:]
        codes += comp

    return {"code":code_,"embeds":codes}


def compile(file, embedded = False):
    comp = cp.File(file, embedded = embedded)

    #PRE-COMPILE#
    comp.preconfigure()
    while(comp.running):
        comp.read_line()

    if comp.core_stacks:
        grid = comp.core.arrange_stacks_v1()
        comp.core.update_stacks(grid)

    comp.combine_stack_lists()
    comp.set_end_caps()

    Code = comp.get_code()
    CnE = format_embeddings(Code)
    Code = CnE["code"]           #string
    Embeddings = CnE["embeds"]  #list

    Code = Code.replace("\\", "")
    Code = Code.replace(".0 "," ")
    Code = Code.replace("~0 ","~ ")
    quote_hierarchy = LU.thread_quotes(Code)
    Code = LU.inject_escapes(Code, quote_hierarchy)
    #quote_hierarchy = LU.thread_quotes(Code, char = "\'")
    #Code = LU.inject_escapes(Code, quote_hierarchy)


    #TODO
    if len(Code) > 32500:
        #dir = input("World Folder: ")
        #dir = r"C:\Users\litme\AppData\Roaming\.minecraft\saves\1_20 Monolith\data\loot_tables\custom"
        #os.chdir(dir)

        print("\n" + file)
        print("\nMax Length Exceeded!")
        print("Program a function generator in the files!")

        #data = LU.make_datapack("summon minecraft:falling_block ~ ~1 ~ " + Code)

        #data = json.dumps(data)

        #with open("limit.json", mode = "w") as file:
        #    #file.write(data)
        #   json.dump(data, file)

        raise Exception


    return [{"file":file,"code":Code}] + Embeddings
