import os
import RunCompiler as run
import Lookup as LU


def main():
    os.chdir(r".\Compiler Scripts")

    Codes = run.compile("Sandworm.txt")
    if Codes == None:
        return 1

    Debug = run.compile("Debugger.txt")[0]["code"]

    for cmd in Codes[::-1]:
        code = cmd["code"]
        print("\n")
        print(cmd["file"] + ":")
        print(code)
        print(f"\ncharacters: {len(code)}")
        print(f"Number of \\escapes\\: {len(code)-len(code.replace("\\",""))}")

    #print("\n\nDebugger: " + Debug)

main()