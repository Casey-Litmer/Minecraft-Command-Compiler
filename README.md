One of my first projects in python.

Back in an old version of Minecraft, I figured out that you can edit the nbt data in a falling block to a preloaded command block and stack multiple of those entities on top of eachother.  To prevent these stacks from becoming too tall, I made the last two command blocks summon a new stack and delete the blocks that have already run below it.  It then assembles a chain of blocks that run commands targetting invisible items spread in a radius.  Amazingly, all of this can be stored in a single command with nested nbt data to summon a command block monolith!  I made a bunch of terraformers that created custom biomes and enemies, but changes in the game's nbt structure completely broke my commands.

7 years later I decided to try and recreate this for the new nbt structure.  I originally painstakingly wrote the embedded commands by hand and substituted the chain block commands into comments I left.  This script completely automates all of that by compiling a custom domain specific language into a single in game command!  I wrote this a while ago so I don't remember exactrly how it works, nor do I want to interpret my terribly formatted code, but here's a quick overview:

(Create a new text file in Compiler Scripts)
- '#' Comments can only be placed at the beginning of the line.  The compiler will skip these
- Start with Dim x y: to define the width and height of the monolith
- Blocks outer inner: to define the blocks it is made out of (minecraft block names)
-  Include Source: includes a copy of the source command inside the monolith.  (This can be used for monolith self propagation)

- SETUP: Beginning of the init block.  All commands here are for changing gamerules, defining scoreboard variables, and loading the area.  This will only run once

- CORE: The place where the guts of the monolith live.  Write your commands in order and make sure there are no more than the width x height!  
    - There is some additional syntax I added within the DSL that allows you to shift relative coordinates to center on the monolith, but I don't have time to document this today.

- POST: This section runs once after the core is set up.  This is for commands that require the structure to already be built.  In most of my scripts I have included some util levers to control and debug the machine which you can turn off.


There is no user interface for this script currently but I plan on integrating my MenuCMD library to give the common player access to this.  All you have to do is run main.py directly and set the name of the script you wish to compile in `Codes = run.compile(...)`..  Then copy the output command into a command block and power it (these commands are often too long to run in chat).  Also make sure you have ~6 blocks of vertical space!

I have included a bunch of scripts that add fun things to the game that you can experiment with!  I will add more to these docs when I have time to work on this project again.