"""Godot Phone Lab: tests the screens, layout and smoothness of a Godot game, on the PC and on simulated Android phones.
Run it from the folder of the game:  python addons/phonelab/phonelab.py --help"""
import sys

if sys.version_info < (3, 11):
    sys.exit('Godot Phone Lab needs Python 3.11 or newer (this is %d.%d).' % sys.version_info[:2])
sys.dont_write_bytecode = True
from labkit.main import main

if __name__ == '__main__':
    sys.exit(main())
