#!/usr/bin/env python3

# File: bluecon.py
# Author: Hadi Cahyadi <cumulus13@gmail.com>
# Date: 2026-01-05
# Description: 
# License: MIT

import os
import argparse
from licface import CustomRichHelpFormatter
import subprocess
import sys
from pathlib import Path
try:
    from ._bluecon import BlueCon
except:
    from _bluecon import BlueCon

def usage():
    parser = argparse.ArgumentParser(prog='bluecon', formatter_class=CustomRichHelpFormatter)
    parser.add_argument('-r', '--remote', help="Remotetly", action='store_true')
    parser.add_argument('-H', '--hostname', help="Remote ssh hostname", default="222.222.222.5")
    parser.add_argument('-U', '--username', help="Remote ssh username", default="root")
    parser.add_argument('-P', '--port', help='Remote ssh port', default=22, type=int)
    parser.add_argument('-K', '--key', help='SSH Key file full path', default=r"C:\msys64\home\LICFACE\.ssh\id_rsa")
    parser.add_argument('--debug', help="Debugging process", action='store_true')

    if len(sys.argv) == 1:
        parser.print_help()
        cls.main()
        sys.exit(1)

    args = parser.parse_args()
    
    if args.remote:
        subprocess.run(
            [
                sys.executable,
                str(Path(__file__).parent / '_bluecon.py'),
                '-r'
                
            ],
            creationflags=subprocess.CREATE_NEW_CONSOLE
        )
    else:
        parser.print_help()
        return


if __name__ == '__main__':
    usage()



