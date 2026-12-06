# This is suss
# Suss values rank from +1 (probably ok) to 0 (unknown) to -1 (probably bad)
# Input: dictionary key:value_that_can_be_converted_to_string

# stdlib
import json
import logging
# for main
import sys
import argparse
from pathlib import Path
import pprint

# My own stuff
from validcombo import test_known_combination
from refstorage import RefStorage, log as refstorage_log
from tools import load_ref_file, average
import  inst_specific as local
from itersheets.itersheets import Reader, Writer, new_column_action
from itersheets import style
from sussvector import SussVector

# Set up basic logging
#LOGLEVEL = logging.DEBUG
LOGLEVEL = logging.INFO
logging.basicConfig(format='%(levelname)s:%(message)s', level=LOGLEVEL)
log = logging.getLogger(__name__)
#refstorage_log = log

def num2hex(n):
    rv = "0x%0.2X" % n
    return rv[2:]

# Set colors to range from deep red at -1 to deep green at +1 
colormap = {}
for x in range(-10,11,1):
    rowstyle = style.iterStyle()
    if x <0: # Value is [-10,-1]
        toneval = int(255*(10+x)/10.0)
        rowstyle.bgcolor = "FF"+ num2hex(toneval)*2
    elif x == 0: # Neutral light grey
        rowstyle.bgcolor = "DDDDDD"
    else: # Value is [1,10]
        toneval = int(255*(10-x)/10.0)
        tone = num2hex(toneval)
        rowstyle.bgcolor = tone + "FF"+ tone
    colormap[ float(x)/10 ] = rowstyle


def color_from_sussvalue(x):
    # Round up to 0.1
    return colormap[round(x, 1)]

if __name__ == '__main__':
    print("Testing the susso-o-meter\n")
    ap = argparse.ArgumentParser()
    ap.add_argument("-i", dest="input_file", type=Path, help="input (target) data file")
    ap.add_argument('reference_files', type=Path, nargs="+")
    args = ap.parse_args()
    # Load refence data
    refdata = []
    for fpath in args.reference_files: # Read all reference files
        log.debug(f"Reading reference data file {fpath}.")
        filedata = load_ref_file( fpath ) # Tuple of rows
        refdata.append( RefStorage(filedata) )

            
    # Load data to be processed
    datareader = Reader(args.input_file)
    datareader.open()

    # Data writer
    datawriter = Writer("test.xlsx")
    on_new_key = new_column_action.INSERT
    datawriter.open("w",
                    ["suss_value"])
    ok_counter = 0
    for rowcounter, rowdict in enumerate(datareader.dictrows()):
        totalsuss = None
        if local.exclude(rowdict):
            totalsuss = SussVector() # Empty object
            # This row should not be analyzed
            datawriter.add_row_from_dict(rowdict, new_column_action.INSERT)
            continue 
        for ref in refdata:  # Iterate over reference datasets      
            # output: dictionary with same keys, int = [-1...1] values
            if not totalsuss:
                totalsuss = test_known_combination(rowdict, ref)
            else:
                totalsuss += test_known_combination(rowdict, ref)
        # Final results
        total = average(totalsuss, with_zeros=True)
	# Divide by numbers ot tests passed?
#        if total > 0.01 or total < -0.01:
#            print("total suss dict =", pprint.pformat(totalsuss) )
#            print("total suss value =", total )
#            print("\n")
        # TODO: How should be assign suss values to individual fields in the combo is bad?
        ok_counter += 1
        rowdict["suss_value"] = total
        datawriter.add_row_from_dict(rowdict, new_column_action.INSERT)
        # Set cell colors based on suss values
        totalsuss["suss_value"] = total
        rowstyles = { k:color_from_sussvalue(v) for k,v in totalsuss.items() }
        datawriter.add_style(rowstyles)
    log.info(f"Processed {rowcounter} rows, of which {ok_counter} had enough data for analysis.")
    datawriter.save()
    datawriter.close()


# Example call
# python src/sussometer/sussometer.py -i testdata/needscompletion_300k_T.xlsx testdata/verbatim_leg_loc.csv testdata/verbatim_loc.csv
