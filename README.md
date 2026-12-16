# sussometer
A tool for asessing the reliability of AI-generated collection label transcriptions. Mainly intended for insect label data. Based on preprocessed proof-read reference data files.

Very much work in progresss and by defaults, assumes a fair bit.

# usage
## Creating reference files
- Edit tools/ref_setup.toml
- run python ref_from_Kotka.py (for Kotka-style data files). For your own formats, you may need to modife the Python file.
## Comparing new data file with 
python sussometer.py -i mydatafile.py ref1.dat ref2.dat ...

# NOTES
sussometer uses the in-development module itersheets to load tabular data.
