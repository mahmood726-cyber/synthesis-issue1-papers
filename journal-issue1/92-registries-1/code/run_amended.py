"""Run code/prepare.py with amendment 1 applied (PROTOCOL_POSTHOC_2.md). Same arguments as prepare.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import amend1
amend1.apply()
import prepare
assert prepare.build_gold is amend1.build_gold, "amendment not applied"
prepare.main(sys.argv[1:])
