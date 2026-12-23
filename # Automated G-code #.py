# Automated G-code #

from pathlib import Path
import numpy as np

# Number of parts & Cool down time
nbr_parts = 2 
z_offset = 0.08                            # Original 0.04, set to 0.07 or 0.08
initial_nozzle_extrusion = 2.8             # Set to around 3.2 
cool_time_min = 60

# Loading original gcode
gcode_file = Path(r"C:\Users\wiggo\Desktop\G-Code\Cube.gcode")
gcode = gcode_file.read_text().splitlines()

# Functions
def Find(InputString, SpecificString):
    
    for n in range(0, len(InputString)):
        if InputString[n] == SpecificString:
            return n
        
    return "String not found"

def AlterAndRemove(InputString, NewString, LineNbr):
    
    if len(NewString) == 0:
        del InputString[LineNbr[0]:LineNbr[len(LineNbr) - 1]]
        InputString[LineNbr[0] - 1:LineNbr[0] - 1] = '\n'
    
    elif isinstance(LineNbr, int) and len(NewString.splitlines()) == 1:
        InputString[LineNbr] = NewString
    
    elif isinstance(LineNbr, np.ndarray):
        for n in range(0, len(LineNbr)):
            InputString[LineNbr[n]] = NewString[n]
    
    return InputString

def Add(InputString, NewString, LineNbr):
    # IS = InputString.splitlines()
    NS = NewString.splitlines()
    
    if isinstance(LineNbr, np.ndarray):
       InputString[LineNbr[0] - 1:LineNbr[len(LineNbr) - 1]] += NS

    else:
        InputString[LineNbr - 1:LineNbr - 1] = NS

    return InputString

# Step 1, Removing Filament Purge
locate_1 = 'M109 S250 ;set nozzle to common flush temp'

n1 = Find(gcode,locate_1)
n1_2 = n1 + 14
n1_range = np.arange(n1,n1_2)

gcode = AlterAndRemove(gcode,'',n1_range)
    
# Step 2, Removing Bed Leveling
locate_2 = 'M1002 judge_flag g29_before_print_flag'

n2 = Find(gcode,locate_2)
n2_2 = n2 + 10
n2_range = np.arange(n2,n2_2)

gcode = AlterAndRemove(gcode,'',n2_range)

# Step 3, Centering
replace_3 = '''G1 X128 Y128
G28 Z PI T300'''

n3 = n2 + 2
n3_2 = n3 + 1

n3_range = np.arange(n3,n3_2)

gcode = Add(gcode,replace_3,n3_range)

# Step 4, Removing Resonance Frequency Calibration
locate_4 = 'G1 X128 Y128 Z10 F20000'

n4 = Find(gcode,locate_4)
n4_2 = n4 + 15
n4_range = np.arange(n4,n4_2)

gcode = AlterAndRemove(gcode,'',n4_range)

# Step 5, Removing Nozzle Load Line
locate_5 = 'G1 X18.0 Y1.0 Z0.8 F18000;Move to start position'

n5 = Find(gcode,locate_5)
n5_2 = n5 + 13
n5_range = np.arange(n5,n5_2)

gcode = AlterAndRemove(gcode,'',n5_range)

# Step 6, Altering Z-offset
locate_6 = 'G29.1 Z-0.04 ; for Textured PEI Plate'
print(locate_6)

n6 = Find(gcode,locate_6)

alter_6 = locate_6.split(' ')
alter_6[1] = 'Z-' + str(z_offset)
alter_6 = (' ').join(alter_6)

gcode[n6] = alter_6                 

# Step 7, Altering Initial Nozzle Temperature
locate_7 = 'M1002 gcode_claim_action : 0'
add_7 = '''M109 S{nozzle_temperature_initial_layer[initial_no_support_extruder]-20}
M104 S[nozzle_temperature_initial_layer]'''

n7 = Find(gcode,locate_7)
n7_2 = n7 + 2
n7_range = np.arange(n7,n7_2)

gcode = Add(gcode,add_7,n7_range)

# Step 8, Altering Initial Nozzle Extrusion
locate_8 = '; FEATURE: Bottom surface'

n8 = Find(gcode,locate_8)
a = gcode[n8+3].split(' ')
a[len(a) -1] = 'E' + str(initial_nozzle_extrusion)
a = (" ").join(a)

gcode = AlterAndRemove(gcode,a,n8 + 3)

# Step 9, Removing Bed Lowering After Finished Print
locate_9 = 'M17 Z0.4 ; lower z motor current to reduce impact if there is something in the bottom'

n9 = Find(gcode,locate_9)
n9_2 = n9 + 8
n9_range = np.arange(n9,n9_2)

gcode = AlterAndRemove(gcode,'',n9_range)

# Step 10, Adding Cooling Post Print
add_10 = '''M400 
M17 Z0.4
G1 Z1 F600
M400
M106 P2 S255
M106 P3 S200
\n'''

for i in range(1,cool_time_min + 1):
    add_10 += 'M190 \n'

add_10 += '''\n
M106 P2 S0
M106 P3 S0
M400
\n'''
 
n10 = n9 + 3

gcode = Add(gcode,add_10,n10)

# Step 11, Adding Part Push off
add_11 = '''G1 Z{max_layer_z - 30} F600 \n
G1 X170 Y254 F600
G1 X120 Y230 F1200
G1 X120 Y25 F300

G1 X120 Y200 F2000
G1 X180 Y200 F2000
G1 X180 Y25 F2000

G1 X180 Y200 F2000
G1 X60 Y200 F2000 
G1 X60 Y25 F2000

'''

n11 = n10 + i + 13

gcode = Add(gcode,add_11,n11)

# Step 12, Removing Finished Command
locate_12 = 'M73 P100 R0'

n12 = Find(gcode,locate_12)

gcode[n12] = ''

# Step 13, Setting Number of Parts Created
for j in range(1,nbr_parts + 1):
    gcode += gcode
    
# Step 14, Creating New gcode File
Path("output.gcode").write_text("\n".join(gcode) + "\n")